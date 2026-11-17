#!/usr/bin/env python3
"""Evidence validator module for SwasthyaSetu.

Responsible for checking relevance and evidence sufficiency,
verifying source metadata and document freshness.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple

logger = logging.getLogger(__name__)


class EvidenceValidator:
    """Validator that checks evidence sufficiency and source validity."""
    
    def __init__(
        self,
        min_supporting_chunks: int = 1,
        max_age_days: int = 365,
        similarity_threshold: float = 0.5,
    ):
        """Initialize the evidence validator.
        
        Args:
            min_supporting_chunks: Minimum number of supporting chunks needed
            max_age_days: Maximum age of documents in days
            similarity_threshold: Minimum similarity score for relevance
        """
        self.min_supporting_chunks = min_supporting_chunks
        self.max_age_days = max_age_days
        self.similarity_threshold = similarity_threshold
    
    def validate_evidence(
        self,
        retrieved_chunks: List[Dict[str, Any]],
        question: str
    ) -> Dict[str, Any]:
        """Validate the retrieved evidence for a question.
        
        Args:
            retrieved_chunks: List of retrieved chunks from retriever
            question: User's original question
        
        Returns:
            Validation result dictionary with status and details
        """
        result = {
            "evidence_sufficient": False,
            "conflicting_evidence": False,
            "outdated_evidence": False,
            "supporting_chunks": [],
            "contradictory_chunks": [],
            "assessment": "Insufficient evidence",
            "recommendation": "Refuse to answer"
        }
        
        if not retrieved_chunks:
            return result
        
        # Analyze chunks for evidence quality
        analysis = self._analyze_chunks(retrieved_chunks)
        
        # Check sufficiency
        if len(analysis["supporting_chunks"]) >= self.min_supporting_chunks:
            result["evidence_sufficient"] = True
            result["supporting_chunks"] = analysis["supporting_chunks"]
            
            # Check for conflicts
            if analysis["has_conflicts"]:
                result["conflicting_evidence"] = True
                result["assessment"] = "Conflicting evidence"
                result["recommendation"] = "Flag conflicting information"
            else:
                result["assessment"] = "Verified evidence"
                result["recommendation"] = "Proceed with answer generation"
        else:
            result["assessment"] = "Insufficient evidence"
            result["recommendation"] = "Refuse to answer"
        
        # Check for outdated information
        if analysis["has_outdated_info"]:
            result["outdated_evidence"] = True
            if not result["conflicting_evidence"]:
                result["assessment"] = "Potentially outdated evidence"
                result["recommendation"] = "Flag as potentially outdated"
        
        return result
    
    def _analyze_chunks(
        self,
        chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze retrieved chunks for evidence quality.
        
        Args:
            chunks: List of retrieved chunks with metadata
        
        Returns:
            Analysis dictionary with chunk categorization
        """
        analysis = {
            "supporting_chunks": [],
            "contradictory_chunks": [],
            "has_conflicts": False,
            "has_outdated_info": False,
            "source_organizations": set(),
        }
        
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            text = chunk.get("text", "")
            
            # Track source organizations
            org = metadata.get("organization", "")
            if org:
                analysis["source_organizations"].add(org)
            
            # Simple heuristic: check for keywords that might indicate
            # outdated or conflicting information
            # Match explicit claims that the guidance itself is stale or that
            # sources disagree. Bare words like "old" or "however" appear in
            # almost every health document ("older adults", "however") and must
            # not be read as conflicts or staleness.
            outdated_keywords = [
                "is outdated",
                "has been superseded",
                "superseded by",
                "no longer recommended",
                "withdrawn guidance",
                "deprecated recommendation",
            ]
            conflict_keywords = [
                "conflicting evidence",
                "contradictory evidence",
                "sources disagree",
                "there is disagreement",
                "conflicting recommendations",
            ]
            
            text_lower = text.lower()
            
            # Check for outdated indicators
            if any(keyword in text_lower for keyword in outdated_keywords):
                analysis["has_outdated_info"] = True
            
            # Check for conflict indicators
            if any(keyword in text_lower for keyword in conflict_keywords):
                analysis["has_conflicts"] = True
            
            # Categorize chunks
            # Chunks from WHO or official ministries are "supporting"
            # Chunks from less authoritative sources or with conflicting views are "contradictory"
            authoritative_orgs = {"WHO", "Ministry of Health", "CDC", "NIH"}
            if org in authoritative_orgs:
                analysis["supporting_chunks"].append(chunk)
            else:
                # Less authoritative but not necessarily conflicting
                if analysis["has_conflicts"]:
                    analysis["contradictory_chunks"].append(chunk)
                else:
                    analysis["supporting_chunks"].append(chunk)
        
        return analysis
    
    def check_source_freshness(
        self,
        metadata: Dict[str, Any],
        max_age_days: int = None
    ) -> bool:
        """Check if a source's publication date is within acceptable age.
        
        Args:
            metadata: Source metadata including publication_date
            max_age_days: Maximum age in days (defaults to self.max_age_days)
        
        Returns:
            True if source is fresh enough, False otherwise
        """
        if max_age_days is None:
            max_age_days = self.max_age_days
        
        publication_date = metadata.get("publication_date")
        if not publication_date:
            # No date available - assume fresh enough but note it
            return True  # Unknown date, proceed with caution
        
        try:
            # Parse publication date
            from datetime import datetime, timedelta
            
            if isinstance(publication_date, str):
                pub_date = datetime.strptime(publication_date, "%Y-%m-%d")
            elif isinstance(publication_date, datetime):
                pub_date = publication_date
            else:
                return True  # Can't parse, proceed with caution
            
            # Check age
            age = datetime.now() - pub_date
            return age.days <= max_age_days
            
        except (ValueError, TypeError) as e:
            logger.warning(f"Could not parse publication date: {e}")
            return True  # Can't determine, proceed with caution