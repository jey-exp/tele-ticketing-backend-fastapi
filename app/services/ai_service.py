from typing import Optional
import google.generativeai as genai
from app.core.config import settings
from app.models.models import TicketPriority, TicketSeverity, Ticket
from app.schemas.schemas import TriageSuggestion
import logging
import json

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            self.model = None
            logger.warning("GEMINI_API_KEY not configured. AI features will be disabled.")

    def triage_ticket(self, ticket: Ticket) -> Optional[TriageSuggestion]:
        """
        Use AI to suggest priority, severity, and team for a ticket
        """
        if not self.model:
            logger.warning("AI model not configured. Returning default triage.")
            return TriageSuggestion(
                priority=TicketPriority.MEDIUM,
                severity=TicketSeverity.MEDIUM,
                suggested_team=None,
                reasoning="AI service not configured. Default values assigned."
            )

        try:
            prompt = f"""
You are a telecom network operations expert. Analyze this support ticket and provide triage recommendations.

Ticket Title: {ticket.title}
Ticket Description: {ticket.description or "No description provided"}
Category: {ticket.category.value}

Based on this information, provide:
1. Priority (HIGH, MEDIUM, or LOW)
2. Severity (CRITICAL, HIGH, MEDIUM, LOW, or TRIVIAL)
3. Suggested team type (e.g., "Network Team", "Field Engineers", "NOC Team", or null if unclear)
4. Brief reasoning for your recommendations

Respond in JSON format:
{{
    "priority": "HIGH|MEDIUM|LOW",
    "severity": "CRITICAL|HIGH|MEDIUM|LOW|TRIVIAL",
    "suggested_team": "team name or null",
    "reasoning": "brief explanation"
}}
"""

            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Try to extract JSON from the response
            # Sometimes the model wraps JSON in markdown code blocks
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(result_text)
            
            return TriageSuggestion(
                priority=TicketPriority[result["priority"]],
                severity=TicketSeverity[result["severity"]],
                suggested_team=result.get("suggested_team"),
                reasoning=result["reasoning"]
            )
            
        except Exception as e:
            logger.error(f"Error during AI triage: {str(e)}")
            # Return default values on error
            return TriageSuggestion(
                priority=TicketPriority.MEDIUM,
                severity=TicketSeverity.MEDIUM,
                suggested_team=None,
                reasoning=f"AI triage failed: {str(e)}. Default values assigned."
            )

    def chat_assistant(
        self, 
        message: str, 
        ticket_context: Optional[Ticket] = None
    ) -> str:
        """
        General chat assistant for customer support
        """
        if not self.model:
            return "I'm sorry, but the AI assistant is currently unavailable. Please contact support directly."

        try:
            context = ""
            if ticket_context:
                context = f"""
You are assisting with the following ticket:
- Ticket ID: {ticket_context.ticket_uid}
- Title: {ticket_context.title}
- Description: {ticket_context.description or "No description"}
- Status: {ticket_context.status.value}
- Category: {ticket_context.category.value}
"""

            prompt = f"""
You are a helpful telecom customer support assistant. Be professional, concise, and helpful.

{context}

Customer message: {message}

Provide a helpful response:
"""

            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error during chat: {str(e)}")
            return "I'm sorry, I encountered an error processing your request. Please try again or contact support."

    def analyze_ticket_for_resolution(self, ticket: Ticket) -> str:
        """
        Analyze a ticket and suggest potential resolutions
        """
        if not self.model:
            return "AI analysis not available."

        try:
            prompt = f"""
You are a telecom network troubleshooting expert. Analyze this ticket and suggest potential solutions.

Ticket: {ticket.title}
Description: {ticket.description or "No description"}
Category: {ticket.category.value}
Priority: {ticket.priority.value if ticket.priority else "Not set"}
Severity: {ticket.severity.value if ticket.severity else "Not set"}

Provide:
1. Likely root causes
2. Recommended troubleshooting steps
3. Potential solutions

Keep your response concise and actionable.
"""

            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error during ticket analysis: {str(e)}")
            return f"Analysis failed: {str(e)}"
