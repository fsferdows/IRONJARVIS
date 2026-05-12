/**
 * JARVIS Cloud Control Plane — Worker Endpoint
 * =============================================
 * The local Mac worker long-polls this endpoint to:
 * 1. Send heartbeats (POST /worker with action=heartbeat)
 * 2. Fetch pending tasks (POST /worker with action=poll)
 * 3. Report task results (POST /worker with action=complete)
 *
 * Security: Requires WORKER_AUTH_TOKEN header.
 */

const fs = require('fs');
const QUEUE_STORE = '/tmp/jarvis_queue.json';

let lastWorkerHeartbeat = 0;

function loadQueue() {
    try { return JSON.parse(fs.readFileSync(QUEUE_STORE, 'utf8')); }
    catch { return []; }
}

function saveQueue(queue) {
    try { fs.writeFileSync(QUEUE_STORE, JSON.stringify(queue, null, 2)); }
    catch (e) { console.error('Queue save failed:', e); }
}

module.exports = async function handler(req, res) {
    // Auth check
    const authToken = process.env.WORKER_AUTH_TOKEN || 'jarvis-worker-secret';
    const provided = req.headers['x-worker-token'] || req.headers['authorization']?.replace('Bearer ', '');
    if (provided !== authToken) {
        return res.status(401).json({ error: 'Unauthorized' });
    }

    if (req.method === 'GET') {
        // Health/status check
        return res.status(200).json({
            ok: true,
            local_online: (Date.now() - lastWorkerHeartbeat) < 90000,
            last_heartbeat: new Date(lastWorkerHeartbeat).toISOString(),
            pending_tasks: loadQueue().filter(q => q.status === 'pending').length,
        });
    }

    if (req.method !== 'POST') {
        return res.status(405).json({ error: 'Method not allowed' });
    }

    const { action, task_id, result } = req.body || {};

    // Heartbeat
    if (action === 'heartbeat') {
        lastWorkerHeartbeat = Date.now();
        const queue = loadQueue();
        const pending = queue.filter(q => q.status === 'pending').length;
        return res.status(200).json({
            ok: true,
            heartbeat_received: true,
            pending_tasks: pending,
        });
    }

    // Poll for tasks
    if (action === 'poll') {
        lastWorkerHeartbeat = Date.now(); // Polling counts as heartbeat
        const queue = loadQueue();
        const pending = queue.filter(q => q.status === 'pending');

        if (pending.length === 0) {
            return res.status(200).json({ ok: true, tasks: [] });
        }

        // Return oldest pending task and mark as processing
        const task = pending[0];
        task.status = 'processing';
        task.picked_at = new Date().toISOString();
        saveQueue(queue);

        return res.status(200).json({ ok: true, tasks: [task] });
    }

    // Complete a task
    if (action === 'complete' && task_id) {
        const queue = loadQueue();
        const task = queue.find(q => q.id === task_id);
        if (task) {
            task.status = result?.success ? 'completed' : 'failed';
            task.completed_at = new Date().toISOString();
            task.result = result || {};
            saveQueue(queue);

            // Send result back to Telegram if there's a chat_id
            if (task.chat_id && result?.message) {
                const token = process.env.TELEGRAM_BOT_TOKEN;
                try {
                    await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            chat_id: task.chat_id,
                            text: `🤖 JARVIS:\n\n${result.message}`,
                        }),
                    });
                } catch (e) {
                    console.error('Failed to send result to Telegram:', e);
                }
            }

            return res.status(200).json({ ok: true, completed: task_id });
        }
        return res.status(404).json({ error: 'Task not found' });
    }

    return res.status(400).json({ error: 'Unknown action. Use: heartbeat, poll, complete' });
};
