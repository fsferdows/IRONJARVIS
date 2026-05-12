"""
JARVIS Advanced Knowledge Graph Engine
=======================================
A graph-based knowledge store that organizes facts as entities and relationships.
Supports multi-domain knowledge (STEAM + general), contextual retrieval,
inference chains, and continuous learning from interactions.

Architecture:
  - Entities: Named nodes with properties and domain tags
  - Relationships: Directed edges between entities with types and confidence
  - Domains: Science, Technology, Engineering, Arts, Mathematics, General, Personal
  - Inference: Basic reasoning chains via relationship traversal
  - Persistence: JSON-based on-disk storage with auto-save
"""

import json
import os
import time
import re
from collections import defaultdict
from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)

# Load SpaCy for Advanced NLP (Item 1 & 2)
try:
    import spacy
    from spacy.matcher import Matcher
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

# ═══════════════════════════════════════════════════════════════════════
#  KNOWLEDGE DOMAINS
# ═══════════════════════════════════════════════════════════════════════

DOMAINS = {
    'science':      {'keywords': ['physics', 'chemistry', 'biology', 'quantum', 'atom', 'molecule', 'cell', 'gene', 'dna', 'evolution', 'gravity', 'relativity', 'thermodynamics', 'entropy', 'photon', 'electron', 'neutron', 'proton', 'organism', 'species', 'ecology']},
    'technology':   {'keywords': ['software', 'hardware', 'computer', 'algorithm', 'database', 'network', 'api', 'server', 'cloud', 'ai', 'machine learning', 'deep learning', 'neural', 'python', 'javascript', 'react', 'deployment', 'devops', 'docker', 'kubernetes', 'microservice', 'framework', 'library', 'git', 'linux', 'macos']},
    'engineering':  {'keywords': ['design', 'architecture', 'system', 'infrastructure', 'electrical', 'mechanical', 'civil', 'structural', 'robotics', 'automation', 'sensor', 'actuator', 'circuit', 'pcb', 'cad', 'manufacturing', 'prototype']},
    'arts':         {'keywords': ['music', 'painting', 'sculpture', 'literature', 'poetry', 'cinema', 'film', 'photography', 'design', 'typography', 'animation', 'creative', 'aesthetic', 'composition', 'color', 'narrative', 'storytelling']},
    'mathematics':  {'keywords': ['algebra', 'calculus', 'geometry', 'statistics', 'probability', 'theorem', 'proof', 'equation', 'matrix', 'vector', 'integral', 'derivative', 'function', 'graph theory', 'number theory', 'topology', 'logic', 'set theory']},
    'cybersecurity': {'keywords': ['security', 'encryption', 'vulnerability', 'exploit', 'firewall', 'penetration', 'audit', 'compliance', 'threat', 'malware', 'phishing', 'authentication', 'authorization', 'oauth', 'jwt', 'ssl', 'tls', 'certificate']},
    'business':     {'keywords': ['startup', 'revenue', 'marketing', 'customer', 'product', 'strategy', 'growth', 'investment', 'finance', 'management', 'leadership', 'innovation', 'saas', 'b2b', 'b2c', 'roi']},
    'ethics':       {'keywords': ['moral', 'right', 'wrong', 'safety', 'alignment', 'principle', 'fairness', 'bias', 'transparency', 'accountability', 'responsibility', 'human-centric']},
    'philosophy':   {'keywords': ['logic', 'reasoning', 'argument', 'theory', 'epistemology', 'ontology', 'existence', 'consciousness', 'mind', 'ethics', 'metaphysics']},
    'psychology':   {'keywords': ['behavior', 'emotion', 'cognition', 'perception', 'memory', 'learning', 'motivation', 'personality', 'social', 'stress', 'anxiety', 'intelligence']},
    'personal':     {'keywords': ['preference', 'habit', 'schedule', 'favorite', 'dislike', 'routine', 'goal', 'health', 'wellness', 'hobby']},
    'general':      {'keywords': []},
}


class Entity:
    """A node in the knowledge graph."""
    
    __slots__ = ['id', 'name', 'entity_type', 'domain', 'properties', 'created_at', 'updated_at', 'confidence', 'access_count']
    
    def __init__(self, name: str, entity_type: str = 'concept', domain: str = 'general', properties: dict = None):
        self.id = f"{entity_type}:{name.lower().replace(' ', '_')}"
        self.name = name
        self.entity_type = entity_type  # concept, person, tool, skill, fact, preference
        self.domain = domain
        self.properties = properties or {}
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self.confidence = 1.0
        self.access_count = 0
    
    def to_dict(self) -> dict:
        return {
            'id': self.id, 'name': self.name, 'entity_type': self.entity_type,
            'domain': self.domain, 'properties': self.properties,
            'created_at': self.created_at, 'updated_at': self.updated_at,
            'confidence': self.confidence, 'access_count': self.access_count,
        }
    
    @classmethod
    def from_dict(cls, d: dict) -> 'Entity':
        e = cls(d['name'], d.get('entity_type', 'concept'), d.get('domain', 'general'), d.get('properties', {}))
        e.id = d['id']
        e.created_at = d.get('created_at', e.created_at)
        e.updated_at = d.get('updated_at', e.updated_at)
        e.confidence = d.get('confidence', 1.0)
        e.access_count = d.get('access_count', 0)
        return e


class Relationship:
    """A directed edge between two entities."""
    
    __slots__ = ['source_id', 'target_id', 'rel_type', 'weight', 'properties', 'created_at']
    
    def __init__(self, source_id: str, target_id: str, rel_type: str = 'related_to', weight: float = 1.0, properties: dict = None):
        self.source_id = source_id
        self.target_id = target_id
        self.rel_type = rel_type  # related_to, is_a, part_of, uses, knows, prefers, causes, enables, inhibits, depends_on, implies, similar_to
        self.weight = weight
        self.properties = properties or {}
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        return {
            'source_id': self.source_id, 'target_id': self.target_id,
            'rel_type': self.rel_type, 'weight': self.weight,
            'properties': self.properties, 'created_at': self.created_at,
        }
    
    @classmethod
    def from_dict(cls, d: dict) -> 'Relationship':
        r = cls(d['source_id'], d['target_id'], d.get('rel_type', 'related_to'), d.get('weight', 1.0), d.get('properties', {}))
        r.created_at = d.get('created_at', r.created_at)
        return r


# ═══════════════════════════════════════════════════════════════════════
#  KNOWLEDGE GRAPH
# ═══════════════════════════════════════════════════════════════════════

class KnowledgeGraph:
    """
    Comprehensive knowledge graph with domain-aware storage, retrieval, 
    inference, and continuous learning.
    """
    
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(data_dir, exist_ok=True)
        
        self.storage_path = os.path.join(data_dir, 'knowledge_graph.json')
        self.entities: Dict[str, Entity] = {}
        self.relationships: List[Relationship] = []
        self.adjacency: Dict[str, List[int]] = defaultdict(list)  # entity_id -> [relationship_indices]
        self.domain_index: Dict[str, Set[str]] = defaultdict(set)  # domain -> {entity_ids}
        self.text_index: Dict[str, Set[str]] = defaultdict(set)    # keyword -> {entity_ids}
        
        self._load()
        self._seed_core_knowledge()
        
        logger.info(f"✓ Knowledge Graph initialized: {len(self.entities)} entities, {len(self.relationships)} relationships")
    
    # ─── PERSISTENCE ──────────────────────────────────────────────────
    
    def _load(self):
        """Load knowledge graph from disk."""
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
            
            for ed in data.get('entities', []):
                entity = Entity.from_dict(ed)
                self.entities[entity.id] = entity
                self.domain_index[entity.domain].add(entity.id)
                self._index_entity(entity)
            
            for rd in data.get('relationships', []):
                rel = Relationship.from_dict(rd)
                idx = len(self.relationships)
                self.relationships.append(rel)
                self.adjacency[rel.source_id].append(idx)
                self.adjacency[rel.target_id].append(idx)
            
            logger.info(f"Knowledge Graph loaded from disk: {len(self.entities)} entities")
        except Exception as e:
            logger.warning(f"Failed to load knowledge graph: {e}")
    
    def _save(self):
        """Persist knowledge graph to disk."""
        try:
            data = {
                'entities': [e.to_dict() for e in self.entities.values()],
                'relationships': [r.to_dict() for r in self.relationships],
                'metadata': {
                    'saved_at': datetime.now().isoformat(),
                    'entity_count': len(self.entities),
                    'relationship_count': len(self.relationships),
                }
            }
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save knowledge graph: {e}")
    
    def _index_entity(self, entity: Entity):
        """Index entity text for fast keyword search."""
        words = set(entity.name.lower().split())
        words.update(entity.properties.get('keywords', []))
        if entity.properties.get('description'):
            words.update(w.lower() for w in entity.properties['description'].split() if len(w) > 3)
        for word in words:
            self.text_index[word].add(entity.id)
    
    # ─── DOMAIN DETECTION ─────────────────────────────────────────────
    
    def detect_domain(self, text: str) -> str:
        """Detect the primary knowledge domain from text."""
        text_lower = text.lower()
        scores = {}
        for domain, info in DOMAINS.items():
            if domain == 'general':
                continue
            score = sum(1 for kw in info['keywords'] if kw in text_lower)
            if score > 0:
                scores[domain] = score
        
        if scores:
            return max(scores, key=scores.get)
        return 'general'
    
    # ─── ENTITY MANAGEMENT ────────────────────────────────────────────
    
    def add_entity(self, name: str, entity_type: str = 'concept', domain: str = None, 
                   properties: dict = None, auto_detect_domain: bool = True) -> Entity:
        """Add or update an entity in the graph."""
        if domain is None and auto_detect_domain:
            domain = self.detect_domain(name + ' ' + str(properties or ''))
        elif domain is None:
            domain = 'general'
        
        entity = Entity(name, entity_type, domain, properties)
        
        if entity.id in self.entities:
            existing = self.entities[entity.id]
            existing.properties.update(entity.properties)
            existing.updated_at = datetime.now().isoformat()
            existing.confidence = min(1.0, existing.confidence + 0.05)
            self._index_entity(existing)
            return existing
        
        self.entities[entity.id] = entity
        self.domain_index[domain].add(entity.id)
        self._index_entity(entity)
        self._save()
        return entity
    
    def add_relationship(self, source_name: str, target_name: str, rel_type: str = 'related_to',
                        weight: float = 1.0, properties: dict = None,
                        source_type: str = 'concept', target_type: str = 'concept') -> Relationship:
        """Add a relationship between two entities (creates entities if needed)."""
        source = self.add_entity(source_name, source_type)
        target = self.add_entity(target_name, target_type)
        
        # Check for duplicate relationship
        for idx in self.adjacency.get(source.id, []):
            rel = self.relationships[idx]
            if rel.source_id == source.id and rel.target_id == target.id and rel.rel_type == rel_type:
                rel.weight = min(2.0, rel.weight + 0.1)
                self._save()
                return rel
        
        rel = Relationship(source.id, target.id, rel_type, weight, properties)
        idx = len(self.relationships)
        self.relationships.append(rel)
        self.adjacency[source.id].append(idx)
        self.adjacency[target.id].append(idx)
        self._save()
        return rel
    
    # ─── QUERYING ─────────────────────────────────────────────────────
    
    def search(self, query: str, domain: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Search the knowledge graph for relevant entities."""
        query_words = set(query.lower().split())
        candidates: Dict[str, float] = {}
        
        for word in query_words:
            for entity_id in self.text_index.get(word, set()):
                candidates[entity_id] = candidates.get(entity_id, 0) + 1.0
        
        # Boost entities in the requested domain
        if domain:
            for eid in self.domain_index.get(domain, set()):
                if eid in candidates:
                    candidates[eid] *= 1.5
        
        # Boost by confidence and access frequency
        for eid, score in list(candidates.items()):
            entity = self.entities[eid]
            candidates[eid] = score * entity.confidence * (1 + 0.01 * entity.access_count)
        
        sorted_ids = sorted(candidates, key=candidates.get, reverse=True)[:limit]
        
        results = []
        for eid in sorted_ids:
            entity = self.entities[eid]
            entity.access_count += 1
            
            # Get related entities
            related = self.get_neighbors(eid, max_depth=1)
            
            results.append({
                'entity': entity.to_dict(),
                'score': candidates[eid],
                'related': [self.entities[rid].name for rid in related if rid != eid][:5],
            })
        
        return results
    
    def get_neighbors(self, entity_id: str, max_depth: int = 1) -> Set[str]:
        """Get all entities connected to a given entity within max_depth hops."""
        visited = {entity_id}
        frontier = {entity_id}
        
        for _ in range(max_depth):
            next_frontier = set()
            for eid in frontier:
                for rel_idx in self.adjacency.get(eid, []):
                    rel = self.relationships[rel_idx]
                    neighbor = rel.target_id if rel.source_id == eid else rel.source_id
                    if neighbor not in visited:
                        visited.add(neighbor)
                        next_frontier.add(neighbor)
            frontier = next_frontier
        
        return visited
    
    def infer(self, entity_name: str, rel_type: str = None, max_depth: int = 2) -> List[Dict[str, Any]]:
        """
        Inference engine: traverse relationships to find connected knowledge.
        Returns a chain of reasoning from the source entity.
        """
        entity_id = f"concept:{entity_name.lower().replace(' ', '_')}"
        if entity_id not in self.entities:
            # Try other entity types
            for eid, e in self.entities.items():
                if e.name.lower() == entity_name.lower():
                    entity_id = eid
                    break
            else:
                return []
        
        chains = []
        visited = {entity_id}
        queue = [(entity_id, [], 0)]
        
        while queue:
            current_id, path, depth = queue.pop(0)
            if depth >= max_depth:
                continue
            
            for rel_idx in self.adjacency.get(current_id, []):
                rel = self.relationships[rel_idx]
                if rel_type and rel.rel_type != rel_type:
                    continue
                
                neighbor_id = rel.target_id if rel.source_id == current_id else rel.source_id
                if neighbor_id in visited:
                    continue
                
                visited.add(neighbor_id)
                neighbor = self.entities.get(neighbor_id)
                if not neighbor:
                    continue
                
                step = {
                    'from': self.entities[current_id].name,
                    'relationship': rel.rel_type,
                    'to': neighbor.name,
                    'confidence': rel.weight * neighbor.confidence,
                }
                new_path = path + [step]
                chains.append({
                    'conclusion': neighbor.name,
                    'chain': new_path,
                    'total_confidence': min(s['confidence'] for s in new_path),
                    'depth': depth + 1,
                })
                queue.append((neighbor_id, new_path, depth + 1))
        
        return sorted(chains, key=lambda c: c['total_confidence'], reverse=True)
    
    # ─── LEARNING FROM TEXT ───────────────────────────────────────────
    
    def learn_from_text(self, text: str, source: str = 'interaction') -> int:
        """
        Extract entities and relationships from natural language text.
        Returns the number of new facts learned.
        """
        facts_learned = 0
        domain = self.detect_domain(text)
        
        # Extract quoted terms as potential entities
        quoted = re.findall(r'"([^"]+)"', text) + re.findall(r"'([^']+)'", text)
        for term in quoted:
            if len(term) > 2 and len(term) < 50:
                self.add_entity(term, 'concept', domain, {'source': source, 'context': text[:200]})
                facts_learned += 1
        
        # Extract "X is Y" patterns
        is_patterns = re.findall(r'(\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:is|are|was|were)\s+(?:a|an|the)\s+(\w+(?:\s+\w+){0,3})', text)
        for subject, obj in is_patterns:
            self.add_relationship(subject, obj, 'is_a')
            facts_learned += 1
        
        # Extract "X uses Y" patterns  
        uses_patterns = re.findall(r'(\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:uses?|utilizes?|requires?)\s+(\w+(?:\s+\w+){0,3})', text)
        for subject, obj in uses_patterns:
            self.add_relationship(subject, obj, 'uses')
            facts_learned += 1
        
        # Extract "X causes Y" patterns
        causes_patterns = re.findall(r'(\b[A-Z][a-z]+(?:\s+[a-z]+){0,3})\s+(?:causes?|leads?\s+to|results?\s+in)\s+(\w+(?:\s+\w+){0,3})', text)
        for subject, obj in causes_patterns:
            self.add_relationship(subject, obj, 'causes')
            facts_learned += 1
        
        if facts_learned > 0:
            self._save()
        
        return facts_learned

    def advanced_knowledge_fusion(self, text: str) -> Dict[str, Any]:
        """
        Superior AGI Module: Uses spaCy NER and dependency parsing to extract facts.
        Implements Item 2: Entity Recognition & Relation Extraction.
        """
        if not nlp:
            return {"success": False, "error": "SpaCy not loaded"}
        
        doc = nlp(text)
        entities_found = []
        relations_found = []
        
        # 1. Entity Recognition
        for ent in doc.ents:
            etype = 'concept'
            if ent.label_ in ['PERSON', 'ORG']: etype = 'person'
            elif ent.label_ == 'GPE': etype = 'location'
            elif ent.label_ in ['DATE', 'TIME']: etype = 'fact'
            
            domain = self.detect_domain(ent.text)
            self.add_entity(ent.text, etype, domain, {"label": ent.label_, "source": "nlp_fusion"})
            entities_found.append({"text": ent.text, "label": ent.label_})
            
        # 2. Simple Relation Extraction (Subject -> Verb -> Object)
        for chunk in doc.noun_chunks:
            subject = chunk.text
            verb = chunk.root.head
            if verb.pos_ == "VERB":
                for child in verb.children:
                    if child.dep_ in ["dobj", "attr", "prep"]:
                        obj = " ".join([t.text for t in child.subtree])
                        self.add_relationship(subject, obj, rel_type=verb.lemma_)
                        relations_found.append({"s": subject, "r": verb.lemma_, "o": obj})

        self._save()
        return {
            "success": True, 
            "entities": entities_found, 
            "relations": relations_found,
            "message": f"Successfully fused {len(entities_found)} entities and {len(relations_found)} relations into AGI knowledge graph."
        }
    
    def learn_preference(self, user: str, preference_key: str, preference_value: str):
        """Store a user preference as a knowledge graph relationship."""
        user_entity = self.add_entity(user, 'person', 'personal')
        pref_entity = self.add_entity(preference_value, 'preference', 'personal', {'key': preference_key})
        self.add_relationship(user, preference_value, 'prefers', properties={'key': preference_key})
    
    # ─── CONTEXT AUGMENTATION ─────────────────────────────────────────
    
    def get_context_for_query(self, query: str, max_facts: int = 5) -> str:
        """
        Generate a context string from the knowledge graph for a given query.
        This is injected into LLM prompts to enhance responses.
        """
        results = self.search(query, limit=max_facts)
        if not results:
            return ""
        
        context_parts = []
        for r in results:
            entity = r['entity']
            name = entity['name']
            desc = entity.get('properties', {}).get('description', '')
            related = ', '.join(r.get('related', []))
            
            line = f"- {name}"
            if desc:
                line += f": {desc}"
            if related:
                line += f" (related: {related})"
            context_parts.append(line)
        
        return "KNOWLEDGE CONTEXT:\n" + "\n".join(context_parts)
    
    # ─── STATISTICS ───────────────────────────────────────────────────
    
    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge graph statistics."""
        domain_counts = {d: len(ids) for d, ids in self.domain_index.items() if ids}
        type_counts = defaultdict(int)
        for e in self.entities.values():
            type_counts[e.entity_type] += 1
        
        rel_type_counts = defaultdict(int)
        for r in self.relationships:
            rel_type_counts[r.rel_type] += 1
        
        return {
            'total_entities': len(self.entities),
            'total_relationships': len(self.relationships),
            'domains': dict(domain_counts),
            'entity_types': dict(type_counts),
            'relationship_types': dict(rel_type_counts),
        }
    
    # ─── SEED KNOWLEDGE ───────────────────────────────────────────────
    
    def _seed_core_knowledge(self):
        """Seed the graph with foundational knowledge if empty."""
        if len(self.entities) > 10:
            return
        
        seeds = [
            # Technology foundations
            ('Python', 'tool', 'technology', {'description': 'High-level programming language for general-purpose coding'}),
            ('JavaScript', 'tool', 'technology', {'description': 'Web programming language for frontend and backend'}),
            ('React', 'tool', 'technology', {'description': 'JavaScript library for building user interfaces'}),
            ('Docker', 'tool', 'technology', {'description': 'Container platform for application deployment'}),
            ('Machine Learning', 'concept', 'technology', {'description': 'AI technique that enables computers to learn from data'}),
            ('Neural Network', 'concept', 'technology', {'description': 'Computing system inspired by biological neural networks'}),
            ('API', 'concept', 'technology', {'description': 'Application Programming Interface for software communication'}),
            
            # Science foundations
            ('Quantum Computing', 'concept', 'science', {'description': 'Computing using quantum mechanical phenomena'}),
            ('DNA', 'concept', 'science', {'description': 'Deoxyribonucleic acid — the molecule carrying genetic instructions'}),
            
            # Cybersecurity
            ('Encryption', 'concept', 'cybersecurity', {'description': 'Process of encoding information for security'}),
            ('OAuth', 'concept', 'cybersecurity', {'description': 'Open standard for access delegation'}),
            
            # JARVIS-specific
            ('JARVIS', 'tool', 'technology', {'description': 'Just A Rather Very Intelligent System — AGI assistant'}),
            ('Fs Ferdows', 'person', 'personal', {'description': 'The Boss — primary user and authority'}),
            ('Ollama', 'tool', 'technology', {'description': 'Local LLM inference engine'}),
            ('Telegram', 'tool', 'technology', {'description': 'Messaging platform for JARVIS control'}),
        ]
        
        for name, etype, domain, props in seeds:
            self.add_entity(name, etype, domain, props)
        
        # Seed relationships
        seed_rels = [
            ('JARVIS', 'Python', 'uses'),
            ('JARVIS', 'Ollama', 'uses'),
            ('JARVIS', 'Telegram', 'uses'),
            ('JARVIS', 'Machine Learning', 'uses'),
            ('JARVIS', 'Fs Ferdows', 'serves'),
            ('React', 'JavaScript', 'uses'),
            ('Machine Learning', 'Neural Network', 'uses'),
            ('Neural Network', 'Python', 'uses'),
            ('Docker', 'API', 'enables'),
        ]
        
        for src, tgt, rel in seed_rels:
            self.add_relationship(src, tgt, rel)
        
        self._save()
        logger.info(f"Knowledge Graph seeded with {len(seeds)} core entities")
