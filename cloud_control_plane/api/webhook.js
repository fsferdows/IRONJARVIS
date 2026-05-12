/**
 * JARVIS Cloud Control Plane — Telegram Webhook Handler
 * =====================================================
 * Always-on serverless function that:
 * 1. Receives Telegram messages via webhook
 * 2. Validates boss user_id
 * 3. Routes cloud-executable tasks immediately
 * 4. Queues local-required tasks for the Mac worker
 * 5. Always responds within 1200ms
 *
 * Deploy: vercel --prod (from cloud_control_plane/)
 * Set webhook: POST https://api.telegram.org/bot<TOKEN>/setWebhook?url=<VERCEL_URL>/webhook
 *
 * Environment Variables (set in Vercel Dashboard):
 *   TELEGRAM_BOT_TOKEN — bot token
 *   BOSS_USER_ID — boss Telegram user_id
 *   WORKER_AUTH_TOKEN — shared secret for local worker auth
 */

// In-memory queue (use Vercel KV or Upstash Redis in production)
const QUEUE_STORE = '/tmp/jarvis_queue.json';
const fs = require('fs');

const CLOUD_TASKS = new Set([
    'inbox', 'briefing', 'agenda', 'tasks', 'newtask', 'draft',
    'pending', 'approve', 'deny', 'prefs', 'vip', 'weekplan',
    'followup', 'status', 'meeting',
]);

const WAKE_PHRASES = [
    'jarvis, wake up', 'jarvis wake up', "wake up daddy's house",
    'wake up jarvis', 'hey jarvis', 'jarvis are you there', 'jarvis status',
];

function loadQueue() {
    try { return JSON.parse(fs.readFileSync(QUEUE_STORE, 'utf8')); }
    catch { return []; }
}

function saveQueue(queue) {
    try { fs.writeFileSync(QUEUE_STORE, JSON.stringify(queue, null, 2)); }
    catch (e) { console.error('Queue save failed:', e); }
}

// Check if local worker has heartbeated recently
let lastWorkerHeartbeat = 0;
function isLocalOnline() {
    return (Date.now() - lastWorkerHeartbeat) < 90000; // 90s
}

function isWakePhrase(text) {
    const cleaned = text.trim().toLowerCase();
    return WAKE_PHRASES.some(p => cleaned.includes(p));
}

function isCloudTask(text) {
    const cmd = text.split(/\s+/)[0].replace('/', '').toLowerCase();
    return CLOUD_TASKS.has(cmd);
}

async function sendTelegramMessage(chatId, text) {
    const token = process.env.TELEGRAM_BOT_TOKEN;
    const url = `https://api.telegram.org/bot${token}/sendMessage`;
    try {
        await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chat_id: chatId,
                text: `🤖 JARVIS:\n\n${text}`,
            }),
        });
    } catch (e) {
        console.error('Telegram send failed:', e);
    }
}

module.exports = async function handler(req, res) {
    if (req.method !== 'POST') {
        return res.status(200).json({ ok: true, info: 'JARVIS Cloud Control Plane' });
    }

    const body = req.body;
    if (!body || !body.message) {
        return res.status(200).json({ ok: true });
    }

    const msg = body.message;
    const chatId = msg.chat?.id;
    const userId = String(msg.from?.id || '');
    const text = msg.text || '';
    const messageId = String(msg.message_id || '');

    // Admin check
    const bossId = process.env.BOSS_USER_ID || '';
    if (bossId && userId !== bossId) {
        console.log(`Rejected message from non-admin: ${userId}`);
        return res.status(200).json({ ok: true });
    }

    // Log every message
    console.log(`[${new Date().toISOString()}] From:${userId} Chat:${chatId} Text:${text}`);

    // Wake phrase handling
    if (isWakePhrase(text)) {
        const localStatus = isLocalOnline() ? 'online ✅' : 'offline ⚠️';
        const queue = loadQueue();
        const pending = queue.filter(q => q.status === 'pending').length;

        let response = isLocalOnline()
            ? `I'm awake. Local is ${localStatus}. Tell me what to do.`
            : `I'm awake. Local is ${localStatus}.\nI can still handle cloud tasks (email/calendar/messages) now, and I'll queue local tasks until the Mac reconnects.`;

        if (pending > 0) {
            response += `\n📋 ${pending} queued task(s) waiting.`;
        }

        await sendTelegramMessage(chatId, response);
        return res.status(200).json({ ok: true });
    }

    // Route task
    if (isCloudTask(text) || isLocalOnline()) {
        // Cloud-executable or local is online → forward to local worker queue for processing
        // The local worker polls this queue
        const queue = loadQueue();
        queue.push({
            id: `q-${Date.now()}-${messageId}`,
            type: isCloudTask(text) ? 'cloud' : 'local',
            text: text,
            chat_id: chatId,
            user_id: userId,
            message_id: messageId,
            status: 'pending',
            created_at: new Date().toISOString(),
        });
        saveQueue(queue);

        if (!isLocalOnline() && isCloudTask(text)) {
            await sendTelegramMessage(chatId, '⏳ Processing... (cloud mode)');
        }
    } else {
        // Local required but offline → queue as deferred
        const queue = loadQueue();
        queue.push({
            id: `q-${Date.now()}-${messageId}`,
            type: 'deferred_local',
            text: text,
            chat_id: chatId,
            user_id: userId,
            message_id: messageId,
            status: 'pending',
            created_at: new Date().toISOString(),
        });
        saveQueue(queue);

        await sendTelegramMessage(chatId,
            `Queued ✅. Task requires the local Mac which is currently offline.\n` +
            `I'll run this automatically when the Mac reconnects, then I'll report results here.`
        );
    }

    return res.status(200).json({ ok: true });
};
