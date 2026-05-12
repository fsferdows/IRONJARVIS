"""
Contact Manager Module
Stores and retrieves saved contacts for WhatsApp, SMS, Email, etc.
"""

import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
from utils.logger import get_logger

logger = get_logger(__name__)


class ContactManager:
    """Manages saved contacts across all messaging platforms"""
    
    def __init__(self, contacts_file: str = None):
        """Initialize contact manager
        
        Args:
            contacts_file: Path to contacts JSON file (default: data/contacts.json)
        """
        if contacts_file is None:
            # Use data directory
            contacts_file = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'data',
                'contacts.json'
            )
        
        self.contacts_file = contacts_file
        self.contacts = self._load_contacts()
    
    def _load_contacts(self) -> Dict[str, Any]:
        """Load contacts from file"""
        try:
            if os.path.exists(self.contacts_file):
                with open(self.contacts_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load contacts: {e}")
        
        return {
            "contacts": [],
            "aliases": {}  # name -> contact_id mapping
        }
    
    def _save_contacts(self) -> bool:
        """Save contacts to file"""
        try:
            os.makedirs(os.path.dirname(self.contacts_file), exist_ok=True)
            with open(self.contacts_file, 'w') as f:
                json.dump(self.contacts, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Could not save contacts: {e}")
            return False
    
    def add_contact(self, name: str, phone: Optional[str] = None, email: Optional[str] = None,
                   whatsapp: Optional[str] = None, telegram: Optional[str] = None) -> bool:
        """Add or update a contact
        
        Args:
            name: Contact name (must be unique)
            phone: Phone number
            email: Email address
            whatsapp: WhatsApp number (can be different from phone)
            telegram: Telegram ID or username
        
        Returns: True if successful
        """
        try:
            if not name or not name.strip():
                logger.error("Contact name required")
                return False
            
            name = name.strip().title()
            
            # Check if contact already exists
            existing = self.find_contact(name)
            
            if existing:
                # Update existing
                contact_id = existing['id']
                contact = existing
            else:
                # Create new
                contact_id = len(self.contacts.get('contacts', [])) + 1
                contact = {
                    'id': contact_id,
                    'name': name,
                    'added_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                }
                self.contacts.setdefault('contacts', []).append(contact)
            
            # Update fields
            if phone:
                contact['phone'] = phone.strip()
            if email:
                contact['email'] = email.strip().lower()
            if whatsapp:
                contact['whatsapp'] = whatsapp.strip()
            if telegram:
                contact['telegram'] = telegram.strip()
            
            contact['updated_at'] = datetime.now().isoformat()
            
            # Update alias
            self.contacts.setdefault('aliases', {})[name.lower()] = contact_id
            
            # Save to file
            if self._save_contacts():
                logger.info(f"✓ Contact saved: {name}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error adding contact: {e}")
            return False
    
    def find_contact(self, name: str) -> Optional[Dict[str, Any]]:
        """Find contact by name (case-insensitive)
        
        Args:
            name: Contact name to search for
        
        Returns: Contact dict or None
        """
        if not name:
            return None
        
        name_lower = name.strip().lower()
        
        # First try exact alias match
        contact_id = self.contacts.get('aliases', {}).get(name_lower)
        if contact_id:
            for contact in self.contacts.get('contacts', []):
                if contact['id'] == contact_id:
                    return contact
        
        # Then try searching by name (partial match)
        for contact in self.contacts.get('contacts', []):
            if contact['name'].lower() == name_lower:
                return contact
            # Partial name match
            if name_lower in contact['name'].lower():
                return contact
        
        return None
    
    def get_contact_by_id(self, contact_id: int) -> Optional[Dict[str, Any]]:
        """Get contact by ID"""
        for contact in self.contacts.get('contacts', []):
            if contact['id'] == contact_id:
                return contact
        return None
    
    def get_contact_number(self, name: str, platform: str = 'whatsapp') -> Optional[str]:
        """Get contact number for specific platform
        
        Args:
            name: Contact name
            platform: 'whatsapp', 'phone', 'email', 'telegram'
        
        Returns: Number/address or None
        """
        contact = self.find_contact(name)
        if not contact:
            return None
        
        # Try platform-specific field first
        if platform == 'whatsapp':
            return contact.get('whatsapp') or contact.get('phone')
        elif platform == 'phone':
            return contact.get('phone')
        elif platform == 'email':
            return contact.get('email')
        elif platform == 'telegram':
            return contact.get('telegram')
        
        return None
    
    def list_contacts(self, limit: int = None) -> List[Dict[str, Any]]:
        """List all contacts
        
        Args:
            limit: Maximum number to return
        
        Returns: List of contacts
        """
        contacts = self.contacts.get('contacts', [])
        
        # Sort by name
        contacts = sorted(contacts, key=lambda x: x.get('name', ''))
        
        if limit:
            return contacts[:limit]
        return contacts
    
    def delete_contact(self, name: str) -> bool:
        """Delete a contact
        
        Args:
            name: Contact name
        
        Returns: True if deleted
        """
        try:
            contact = self.find_contact(name)
            if not contact:
                logger.warning(f"Contact not found: {name}")
                return False
            
            # Remove from contacts list
            self.contacts['contacts'] = [
                c for c in self.contacts.get('contacts', [])
                if c['id'] != contact['id']
            ]
            
            # Remove from aliases
            name_lower = name.strip().lower()
            if name_lower in self.contacts.get('aliases', {}):
                del self.contacts['aliases'][name_lower]
            
            # Save to file
            self._save_contacts()
            logger.info(f"✓ Contact deleted: {name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting contact: {e}")
            return False
    
    def import_from_dict(self, contacts_dict: List[Dict[str, Any]]) -> int:
        """Import contacts from a list of dicts
        
        Args:
            contacts_dict: List of contact dicts
        
        Returns: Number of contacts imported
        """
        count = 0
        for contact_data in contacts_dict:
            name = contact_data.get('name')
            if self.add_contact(
                name=name,
                phone=contact_data.get('phone'),
                email=contact_data.get('email'),
                whatsapp=contact_data.get('whatsapp'),
                telegram=contact_data.get('telegram')
            ):
                count += 1
        
        logger.info(f"✓ Imported {count} contacts")
        return count


# Global instance
_contact_manager = None


def get_contact_manager() -> ContactManager:
    """Get or create the global contact manager instance"""
    global _contact_manager
    if _contact_manager is None:
        _contact_manager = ContactManager()
    return _contact_manager
