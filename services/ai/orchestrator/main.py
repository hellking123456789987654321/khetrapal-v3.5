"""
AI Agent Orchestrator

Coordinates the multi-agent system for autonomous security operations.
Manages communication between Observer, Analyst, Decision, Executor, and Audit agents.
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
from pydantic import BaseModel
from shared.models import Alert, Incident, AIDecision
from shared.common.logging import get_logger

logger = get_logger("ai.orchestrator")


class AgentType(str, Enum):
    """Types of AI agents"""
    OBSERVER = "observer"
    ANALYST = "analyst"
    DECISION = "decision"
    EXECUTOR = "executor"
    AUDIT = "audit"


class AgentStatus(str, Enum):
    """Agent status"""
    IDLE = "idle"
    PROCESSING = "processing"
    WAITING = "waiting"
    ERROR = "error"


class AgentMessage(BaseModel):
    """Message exchanged between agents"""
    from_agent: AgentType
    to_agent: AgentType
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime = datetime.utcnow()
    correlation_id: str


class AgentResponse(BaseModel):
    """Response from an agent"""
    agent_type: AgentType
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None
    confidence: float
    reasoning: str
    timestamp: datetime = datetime.utcnow()


class BaseAgent:
    """Base class for all AI agents"""
    
    def __init__(self, agent_type: AgentType):
        self.agent_type = agent_type
        self.status = AgentStatus.IDLE
        self.logger = get_logger(f"ai.agent.{agent_type.value}")
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """Process input and generate response"""
        raise NotImplementedError("Subclasses must implement process method")
    
    async def send_message(self, to_agent: AgentType, message: AgentMessage):
        """Send message to another agent"""
        self.logger.info(
            f"Sending message to {to_agent.value}",
            message_type=message.message_type
        )
        # In production, use message queue
        pass
    
    def set_status(self, status: AgentStatus):
        """Update agent status"""
        self.status = status
        self.logger.debug(f"Status changed to {status.value}")


class ObserverAgent(BaseAgent):
    """
    Observer Agent
    
    Responsibilities:
    - Monitor event streams in real-time
    - Initial threat classification
    - Anomaly detection
    - Context gathering
    """
    
    def __init__(self):
        super().__init__(AgentType.OBSERVER)
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Process events and identify potential threats
        
        Input:
        - events: List of security events
        - context: Historical context
        
        Output:
        - potential_threats: List of identified anomalies
        - confidence: Confidence score
        - reasoning: Why flagged as potential threat
        """
        self.set_status(AgentStatus.PROCESSING)
        
        try:
            events = input_data.get("events", [])
            context = input_data.get("context", {})
            
            # In production: Use streaming ML models for real-time analysis
            # For now, demonstrating the structure
            
            potential_threats = []
            
            for event in events:
                # Analyze event
                threat_score = await self._calculate_threat_score(event, context)
                
                if threat_score > 0.7:
                    potential_threats.append({
                        "event_id": event.get("id"),
                        "threat_score": threat_score,
                        "indicators": await self._extract_indicators(event),
                        "context": await self._gather_context(event)
                    })
            
            confidence = self._calculate_confidence(potential_threats)
            reasoning = self._generate_reasoning(potential_threats)
            
            self.set_status(AgentStatus.IDLE)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=True,
                data={
                    "potential_threats": potential_threats,
                    "total_events_analyzed": len(events),
                    "threats_identified": len(potential_threats)
                },
                confidence=confidence,
                reasoning=reasoning
            )
        
        except Exception as e:
            self.logger.exception("Error in Observer agent")
            self.set_status(AgentStatus.ERROR)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=False,
                data={},
                error=str(e),
                confidence=0.0,
                reasoning="Processing failed"
            )
    
    async def _calculate_threat_score(self, event: Dict, context: Dict) -> float:
        """Calculate threat score for an event"""
        # Placeholder for ML model inference
        # In production: Use trained models (Isolation Forest, LSTM, etc.)
        score = 0.5
        
        # Example heuristics
        if "failed_login" in event.get("event_type", ""):
            score += 0.2
        
        if event.get("source_ip") in context.get("known_malicious_ips", []):
            score += 0.3
        
        return min(score, 1.0)
    
    async def _extract_indicators(self, event: Dict) -> List[Dict]:
        """Extract IOCs from event"""
        indicators = []
        
        if "source_ip" in event:
            indicators.append({"type": "ip_address", "value": event["source_ip"]})
        
        if "process_hash" in event:
            indicators.append({"type": "hash_sha256", "value": event["process_hash"]})
        
        return indicators
    
    async def _gather_context(self, event: Dict) -> Dict:
        """Gather additional context"""
        return {
            "historical_occurrences": 0,
            "related_events": [],
            "asset_info": {}
        }
    
    def _calculate_confidence(self, threats: List) -> float:
        """Calculate overall confidence"""
        if not threats:
            return 1.0
        return sum(t["threat_score"] for t in threats) / len(threats)
    
    def _generate_reasoning(self, threats: List) -> str:
        """Generate human-readable reasoning"""
        if not threats:
            return "No anomalies detected in event stream"
        
        return f"Identified {len(threats)} potential threats based on behavioral analysis and threat intelligence"


class AnalystAgent(BaseAgent):
    """
    Analyst Agent
    
    Responsibilities:
    - Event correlation
    - Root cause analysis
    - Attack chain reconstruction
    - Threat assessment
    """
    
    def __init__(self):
        super().__init__(AgentType.ANALYST)
        # In production: Initialize LLM client (GPT-4, Claude, etc.)
        self.llm_client = None
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Analyze threats and correlate events
        
        Input:
        - threats: Potential threats from Observer
        - historical_data: Past incidents and patterns
        
        Output:
        - analysis: Detailed threat analysis
        - attack_chain: Reconstructed attack path
        - mitre_mapping: MITRE ATT&CK techniques
        """
        self.set_status(AgentStatus.PROCESSING)
        
        try:
            threats = input_data.get("threats", [])
            
            # Correlate events
            correlated_threats = await self._correlate_events(threats)
            
            # Reconstruct attack chain
            attack_chains = await self._reconstruct_attack_chain(correlated_threats)
            
            # Map to MITRE ATT&CK
            mitre_mapping = await self._map_to_mitre(attack_chains)
            
            # Generate comprehensive analysis using LLM
            analysis = await self._generate_analysis(
                correlated_threats,
                attack_chains,
                mitre_mapping
            )
            
            self.set_status(AgentStatus.IDLE)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=True,
                data={
                    "analysis": analysis,
                    "attack_chains": attack_chains,
                    "mitre_mapping": mitre_mapping,
                    "correlated_threats": correlated_threats
                },
                confidence=analysis.get("confidence", 0.8),
                reasoning=analysis.get("reasoning", "")
            )
        
        except Exception as e:
            self.logger.exception("Error in Analyst agent")
            self.set_status(AgentStatus.ERROR)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=False,
                data={},
                error=str(e),
                confidence=0.0,
                reasoning="Analysis failed"
            )
    
    async def _correlate_events(self, threats: List) -> List[Dict]:
        """Correlate related threats"""
        # Group threats by various criteria
        correlated = []
        
        # Example: Group by source IP
        ip_groups = {}
        for threat in threats:
            indicators = threat.get("indicators", [])
            for indicator in indicators:
                if indicator["type"] == "ip_address":
                    ip = indicator["value"]
                    if ip not in ip_groups:
                        ip_groups[ip] = []
                    ip_groups[ip].append(threat)
        
        for ip, group in ip_groups.items():
            if len(group) > 1:
                correlated.append({
                    "type": "multi_event_attack",
                    "source_ip": ip,
                    "events": group,
                    "severity": "high"
                })
        
        return correlated
    
    async def _reconstruct_attack_chain(self, correlated: List) -> List[Dict]:
        """Reconstruct attack progression"""
        chains = []
        
        for correlation in correlated:
            events = correlation.get("events", [])
            
            # Sort events chronologically
            sorted_events = sorted(events, key=lambda e: e.get("timestamp", ""))
            
            chain = {
                "stages": [],
                "entry_point": None,
                "current_stage": None
            }
            
            # Identify attack stages
            for event in sorted_events:
                stage = self._identify_attack_stage(event)
                chain["stages"].append(stage)
            
            if chain["stages"]:
                chain["entry_point"] = chain["stages"][0]
                chain["current_stage"] = chain["stages"][-1]
            
            chains.append(chain)
        
        return chains
    
    def _identify_attack_stage(self, event: Dict) -> Dict:
        """Identify MITRE ATT&CK stage"""
        # Placeholder logic
        return {
            "stage": "initial_access",
            "technique": "T1190",
            "description": "Exploit Public-Facing Application",
            "event_id": event.get("event_id")
        }
    
    async def _map_to_mitre(self, attack_chains: List) -> Dict:
        """Map to MITRE ATT&CK framework"""
        mapping = {
            "tactics": set(),
            "techniques": set(),
            "coverage": {}
        }
        
        for chain in attack_chains:
            for stage in chain.get("stages", []):
                mapping["techniques"].add(stage.get("technique"))
        
        mapping["tactics"] = list(mapping["tactics"])
        mapping["techniques"] = list(mapping["techniques"])
        
        return mapping
    
    async def _generate_analysis(
        self,
        threats: List,
        chains: List,
        mitre: Dict
    ) -> Dict:
        """Generate comprehensive analysis using LLM"""
        
        # In production: Use GPT-4/Claude for deep analysis
        # prompt = self._build_analysis_prompt(threats, chains, mitre)
        # llm_response = await self.llm_client.generate(prompt)
        
        # For now, return structured analysis
        return {
            "summary": f"Detected {len(threats)} correlated threats forming {len(chains)} attack chains",
            "severity": "high" if len(chains) > 0 else "medium",
            "confidence": 0.85,
            "reasoning": "Multiple correlated events suggest coordinated attack",
            "recommendations": [
                "Isolate affected systems",
                "Block malicious IPs",
                "Investigate lateral movement"
            ],
            "evidence": threats[:5]  # Top 5 pieces of evidence
        }


class DecisionAgent(BaseAgent):
    """
    Decision Agent
    
    Responsibilities:
    - Risk calculation
    - Response recommendation
    - Priority assignment
    - Impact assessment
    """
    
    def __init__(self):
        super().__init__(AgentType.DECISION)
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Make decision on how to respond
        
        Input:
        - analysis: Threat analysis from Analyst
        - business_context: Business impact data
        - policies: Response policies
        
        Output:
        - decision: Recommended action
        - risk_score: Calculated risk
        - impact_assessment: Expected impact
        """
        self.set_status(AgentStatus.PROCESSING)
        
        try:
            analysis = input_data.get("analysis", {})
            policies = input_data.get("policies", {})
            
            # Calculate risk score
            risk_score = await self._calculate_risk(analysis)
            
            # Assess impact
            impact = await self._assess_impact(analysis, risk_score)
            
            # Recommend action
            recommended_action = await self._recommend_action(
                analysis,
                risk_score,
                impact,
                policies
            )
            
            # Check if human approval required
            requires_approval = await self._check_approval_requirement(
                recommended_action,
                risk_score
            )
            
            self.set_status(AgentStatus.IDLE)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=True,
                data={
                    "decision": recommended_action,
                    "risk_score": risk_score,
                    "impact_assessment": impact,
                    "requires_human_approval": requires_approval,
                    "alternative_actions": await self._generate_alternatives(analysis)
                },
                confidence=0.9,
                reasoning=self._generate_decision_reasoning(
                    recommended_action,
                    risk_score,
                    impact
                )
            )
        
        except Exception as e:
            self.logger.exception("Error in Decision agent")
            self.set_status(AgentStatus.ERROR)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=False,
                data={},
                error=str(e),
                confidence=0.0,
                reasoning="Decision process failed"
            )
    
    async def _calculate_risk(self, analysis: Dict) -> float:
        """Calculate risk score (0-1)"""
        severity_map = {"critical": 1.0, "high": 0.8, "medium": 0.5, "low": 0.3}
        severity = analysis.get("severity", "medium")
        base_risk = severity_map.get(severity, 0.5)
        
        # Adjust based on confidence
        confidence = analysis.get("confidence", 0.5)
        risk_score = base_risk * confidence
        
        # Adjust based on asset criticality
        # In production: query asset database
        
        return min(risk_score, 1.0)
    
    async def _assess_impact(self, analysis: Dict, risk_score: float) -> Dict:
        """Assess business impact"""
        return {
            "affected_systems": analysis.get("affected_systems", []),
            "affected_users": analysis.get("affected_users", []),
            "business_functions": [],
            "financial_impact": "high" if risk_score > 0.7 else "medium",
            "reputational_impact": "medium",
            "regulatory_impact": "low"
        }
    
    async def _recommend_action(
        self,
        analysis: Dict,
        risk_score: float,
        impact: Dict,
        policies: Dict
    ) -> Dict:
        """Recommend response action"""
        
        if risk_score > 0.9:
            action_type = "immediate_isolation"
        elif risk_score > 0.7:
            action_type = "containment"
        elif risk_score > 0.5:
            action_type = "investigation"
        else:
            action_type = "monitoring"
        
        return {
            "action_type": action_type,
            "playbook_id": f"playbook_{action_type}",
            "priority": "critical" if risk_score > 0.8 else "high",
            "targets": impact.get("affected_systems", []),
            "estimated_duration": "15 minutes"
        }
    
    async def _check_approval_requirement(
        self,
        action: Dict,
        risk_score: float
    ) -> bool:
        """Check if human approval is required"""
        # High-risk actions require approval
        if risk_score > 0.9 or action["action_type"] == "immediate_isolation":
            return True
        
        # Check policy settings
        # In production: query policy database
        
        return False
    
    async def _generate_alternatives(self, analysis: Dict) -> List[Dict]:
        """Generate alternative response options"""
        return [
            {"action": "monitor_only", "risk": "low", "impact": "minimal"},
            {"action": "rate_limit", "risk": "medium", "impact": "moderate"},
            {"action": "full_block", "risk": "high", "impact": "significant"}
        ]
    
    def _generate_decision_reasoning(
        self,
        action: Dict,
        risk_score: float,
        impact: Dict
    ) -> str:
        """Generate explanation for decision"""
        return (
            f"Recommended {action['action_type']} based on risk score of {risk_score:.2f}. "
            f"Action prioritized as {action['priority']} due to potential impact on "
            f"{len(impact.get('affected_systems', []))} systems."
        )


class ExecutorAgent(BaseAgent):
    """
    Executor Agent
    
    Responsibilities:
    - Execute response playbooks
    - System remediation
    - Containment actions
    - Rollback operations
    """
    
    def __init__(self):
        super().__init__(AgentType.EXECUTOR)
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Execute approved actions
        
        Input:
        - decision: Decision from Decision Agent
        - approved: Whether action is approved
        
        Output:
        - execution_result: Results of execution
        - actions_taken: List of actions performed
        """
        self.set_status(AgentStatus.PROCESSING)
        
        try:
            decision = input_data.get("decision", {})
            approved = input_data.get("approved", False)
            
            if not approved:
                return AgentResponse(
                    agent_type=self.agent_type,
                    success=False,
                    data={"message": "Action not approved"},
                    error="Awaiting human approval",
                    confidence=1.0,
                    reasoning="Human approval required before execution"
                )
            
            # Execute playbook
            execution_result = await self._execute_playbook(decision)
            
            # Verify execution
            verification = await self._verify_execution(execution_result)
            
            self.set_status(AgentStatus.IDLE)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=execution_result["success"],
                data={
                    "execution_result": execution_result,
                    "verification": verification,
                    "rollback_available": True
                },
                confidence=0.95,
                reasoning=f"Executed {decision['action_type']} successfully"
            )
        
        except Exception as e:
            self.logger.exception("Error in Executor agent")
            self.set_status(AgentStatus.ERROR)
            
            # Attempt rollback
            await self._rollback()
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=False,
                data={},
                error=str(e),
                confidence=0.0,
                reasoning="Execution failed, rollback initiated"
            )
    
    async def _execute_playbook(self, decision: Dict) -> Dict:
        """Execute response playbook"""
        playbook_id = decision.get("playbook_id")
        targets = decision.get("targets", [])
        
        self.logger.info(
            f"Executing playbook {playbook_id}",
            targets=targets
        )
        
        # In production: Actually execute playbook steps
        # For now, simulate execution
        
        actions_taken = []
        
        action_type = decision.get("action_type")
        
        if action_type == "immediate_isolation":
            actions_taken.append(await self._isolate_systems(targets))
        elif action_type == "containment":
            actions_taken.append(await self._contain_threat(targets))
        elif action_type == "investigation":
            actions_taken.append(await self._start_investigation(targets))
        
        return {
            "success": True,
            "playbook_id": playbook_id,
            "actions_taken": actions_taken,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def _isolate_systems(self, targets: List) -> Dict:
        """Isolate affected systems"""
        self.logger.warning(f"Isolating systems: {targets}")
        
        # In production: Call firewall/network APIs
        return {
            "action": "isolate",
            "targets": targets,
            "status": "completed"
        }
    
    async def _contain_threat(self, targets: List) -> Dict:
        """Contain threat"""
        return {
            "action": "contain",
            "targets": targets,
            "status": "completed"
        }
    
    async def _start_investigation(self, targets: List) -> Dict:
        """Start investigation"""
        return {
            "action": "investigate",
            "targets": targets,
            "status": "initiated"
        }
    
    async def _verify_execution(self, result: Dict) -> Dict:
        """Verify execution was successful"""
        # In production: Query systems to verify state
        return {
            "verified": True,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def _rollback(self):
        """Rollback failed execution"""
        self.logger.error("Rolling back failed execution")
        # In production: Restore previous state


class AuditAgent(BaseAgent):
    """
    Audit Agent
    
    Responsibilities:
    - Log all AI decisions
    - Generate explanations
    - Compliance validation
    - Performance monitoring
    """
    
    def __init__(self):
        super().__init__(AgentType.AUDIT)
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResponse:
        """
        Audit and explain AI decisions
        
        Input:
        - all_agent_responses: Responses from all agents
        - decision_chain: Complete decision chain
        
        Output:
        - audit_report: Comprehensive audit report
        - explanation: XAI explanation
        """
        self.set_status(AgentStatus.PROCESSING)
        
        try:
            agent_responses = input_data.get("agent_responses", {})
            
            # Generate audit trail
            audit_trail = await self._generate_audit_trail(agent_responses)
            
            # Generate XAI explanation
            explanation = await self._generate_explanation(agent_responses)
            
            # Validate compliance
            compliance_check = await self._validate_compliance(agent_responses)
            
            # Store audit data
            await self._store_audit_data(audit_trail, explanation)
            
            self.set_status(AgentStatus.IDLE)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=True,
                data={
                    "audit_trail": audit_trail,
                    "explanation": explanation,
                    "compliance_status": compliance_check
                },
                confidence=1.0,
                reasoning="Audit completed successfully"
            )
        
        except Exception as e:
            self.logger.exception("Error in Audit agent")
            self.set_status(AgentStatus.ERROR)
            
            return AgentResponse(
                agent_type=self.agent_type,
                success=False,
                data={},
                error=str(e),
                confidence=0.0,
                reasoning="Audit failed"
            )
    
    async def _generate_audit_trail(self, responses: Dict) -> Dict:
        """Generate complete audit trail"""
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "agents_involved": list(responses.keys()),
            "decision_chain": [
                {
                    "agent": agent,
                    "timestamp": response.timestamp.isoformat(),
                    "decision": response.data,
                    "confidence": response.confidence
                }
                for agent, response in responses.items()
            ],
            "final_outcome": responses.get("executor", {}).data if responses.get("executor") else None
        }
    
    async def _generate_explanation(self, responses: Dict) -> Dict:
        """Generate XAI explanation"""
        return {
            "what": "Autonomous threat response executed",
            "why": self._extract_reasoning(responses),
            "how": self._extract_methodology(responses),
            "confidence": self._aggregate_confidence(responses),
            "evidence": self._collect_evidence(responses),
            "alternatives": responses.get("decision", {}).data.get("alternative_actions", [])
        }
    
    def _extract_reasoning(self, responses: Dict) -> str:
        """Extract reasoning from all agents"""
        reasoning_parts = []
        for agent, response in responses.items():
            reasoning_parts.append(f"{agent}: {response.reasoning}")
        return " | ".join(reasoning_parts)
    
    def _extract_methodology(self, responses: Dict) -> List[str]:
        """Extract methodology"""
        return [
            "Behavioral analysis and anomaly detection",
            "Event correlation and attack chain reconstruction",
            "Risk-based decision making",
            "Automated response execution"
        ]
    
    def _aggregate_confidence(self, responses: Dict) -> float:
        """Aggregate confidence scores"""
        if not responses:
            return 0.0
        confidences = [r.confidence for r in responses.values()]
        return sum(confidences) / len(confidences)
    
    def _collect_evidence(self, responses: Dict) -> List[Dict]:
        """Collect evidence used in decision"""
        evidence = []
        for agent, response in responses.items():
            if "evidence" in response.data:
                evidence.extend(response.data["evidence"])
        return evidence
    
    async def _validate_compliance(self, responses: Dict) -> Dict:
        """Validate compliance with policies"""
        return {
            "compliant": True,
            "policies_checked": ["response_policy", "approval_policy"],
            "violations": []
        }
    
    async def _store_audit_data(self, trail: Dict, explanation: Dict):
        """Store audit data for compliance"""
        # In production: Store in tamper-proof log
        self.logger.audit(
            action="ai_decision",
            resource="threat_response",
            result="success",
            audit_trail=trail,
            explanation=explanation
        )


class AIOrchestrator:
    """
    Main orchestrator for multi-agent system
    """
    
    def __init__(self):
        self.logger = get_logger("ai.orchestrator")
        
        # Initialize agents
        self.observer = ObserverAgent()
        self.analyst = AnalystAgent()
        self.decision = DecisionAgent()
        self.executor = ExecutorAgent()
        self.audit = AuditAgent()
    
    async def process_threat(
        self,
        events: List[Dict],
        context: Dict,
        autonomous_mode: bool = False
    ) -> Dict:
        """
        Complete autonomous threat processing pipeline
        
        Args:
            events: Security events to analyze
            context: Additional context
            autonomous_mode: Whether to execute without human approval
        
        Returns:
            Complete processing result with audit trail
        """
        self.logger.info(
            "Starting autonomous threat processing",
            event_count=len(events),
            autonomous_mode=autonomous_mode
        )
        
        agent_responses = {}
        
        # Step 1: Observer - Monitor and detect
        observer_response = await self.observer.process({
            "events": events,
            "context": context
        })
        agent_responses["observer"] = observer_response
        
        if not observer_response.data.get("potential_threats"):
            self.logger.info("No threats detected")
            return {"status": "no_threats", "audit": agent_responses}
        
        # Step 2: Analyst - Analyze and correlate
        analyst_response = await self.analyst.process({
            "threats": observer_response.data["potential_threats"],
            "historical_data": context.get("historical_data", {})
        })
        agent_responses["analyst"] = analyst_response
        
        # Step 3: Decision - Decide on action
        decision_response = await self.decision.process({
            "analysis": analyst_response.data.get("analysis", {}),
            "business_context": context.get("business_context", {}),
            "policies": context.get("policies", {})
        })
        agent_responses["decision"] = decision_response
        
        # Step 4: Executor - Execute action (if approved)
        approved = autonomous_mode or not decision_response.data.get("requires_human_approval")
        
        if approved:
            executor_response = await self.executor.process({
                "decision": decision_response.data["decision"],
                "approved": approved
            })
            agent_responses["executor"] = executor_response
        else:
            self.logger.warning("Action requires human approval")
            agent_responses["executor"] = AgentResponse(
                agent_type=AgentType.EXECUTOR,
                success=False,
                data={"awaiting_approval": True},
                error="Human approval required",
                confidence=1.0,
                reasoning="High-risk action requires human oversight"
            )
        
        # Step 5: Audit - Audit and explain
        audit_response = await self.audit.process({
            "agent_responses": agent_responses,
            "decision_chain": self._build_decision_chain(agent_responses)
        })
        agent_responses["audit"] = audit_response
        
        return {
            "status": "completed",
            "autonomous_execution": approved,
            "agent_responses": agent_responses,
            "audit_trail": audit_response.data.get("audit_trail"),
            "explanation": audit_response.data.get("explanation")
        }
    
    def _build_decision_chain(self, responses: Dict) -> List[Dict]:
        """Build complete decision chain"""
        chain = []
        for agent_type, response in responses.items():
            chain.append({
                "agent": agent_type,
                "timestamp": response.timestamp,
                "decision": response.data,
                "confidence": response.confidence,
                "reasoning": response.reasoning
            })
        return chain


# Example usage
async def main():
    """Example usage of AI orchestrator"""
    orchestrator = AIOrchestrator()
    
    # Sample events
    events = [
        {
            "id": "evt-001",
            "event_type": "failed_login",
            "source_ip": "192.168.1.100",
            "timestamp": datetime.utcnow().isoformat()
        },
        {
            "id": "evt-002",
            "event_type": "privilege_escalation",
            "source_ip": "192.168.1.100",
            "timestamp": datetime.utcnow().isoformat()
        }
    ]
    
    context = {
        "known_malicious_ips": ["192.168.1.100"],
        "policies": {"autonomous_mode": True}
    }
    
    result = await orchestrator.process_threat(
        events=events,
        context=context,
        autonomous_mode=False  # Require human approval
    )
    
    print("Processing complete:")
    print(f"Status: {result['status']}")
    print(f"Autonomous: {result['autonomous_execution']}")
    print(f"Explanation: {result['explanation']}")


if __name__ == "__main__":
    asyncio.run(main())
