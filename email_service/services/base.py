from abc import ABC, abstractmethod
from typing import List, Optional, Any
from dataclasses import dataclass

@dataclass
class EmailMessage:
    subject: str
    body: str
    to: List[str]
    from_email: Optional[str] = None
    html_body: Optional[str] = None
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None
    attachments: Optional[List[Any]] = None

class BaseEmailAdapter(ABC):
    """
    Abstract base class for email adapters.
    """
    
    @abstractmethod
    def send(self, message: EmailMessage) -> bool:
        """
        Send an email message.
        
        Args:
            message (EmailMessage): The email message to send.
            
        Returns:
            bool: True if sent successfully, False otherwise.
        """
        pass
