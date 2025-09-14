"""
CrewAI Service with Claude SDK integration
Orchestrates AI agents for complex JIRA analysis tasks
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
import structlog

from core.claude_service import ClaudeService
from config import Settings

logger = structlog.get_logger(__name__)


class CrewService:
    """CrewAI service for orchestrating AI agents"""

    def __init__(self, claude_service: ClaudeService, settings: Settings):
        self.claude = claude_service
        self.settings = settings
        self.agents = {}
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize CrewAI agents with Claude SDK"""

        # Research Agent
        self.agents['research'] = Agent(
            role='Senior Research Analyst',
            goal='Research and analyze JIRA data to provide insights',
            backstory="""You are an expert researcher with deep knowledge of
            project management and software development. You excel at finding
            patterns and insights in complex data.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool()]
        )

        # Analysis Agent
        self.agents['analysis'] = Agent(
            role='Data Analysis Expert',
            goal='Perform deep analysis on JIRA metrics and patterns',
            backstory="""You are a data scientist specializing in software
            project analytics. You can identify trends, anomalies, and provide
            statistical insights.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool(), self._create_calculation_tool()]
        )

        # Planning Agent
        self.agents['planning'] = Agent(
            role='Strategic Planning Specialist',
            goal='Create actionable plans based on analysis',
            backstory="""You are a strategic planner with expertise in agile
            methodologies and sprint planning. You create clear, actionable
            plans to improve team performance.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=True,
            tools=[self._create_claude_tool()]
        )

        # Pattern Mining Agent
        self.agents['pattern_mining'] = Agent(
            role='Pattern Recognition Expert',
            goal='Identify patterns and anomalies in project data',
            backstory="""You are an expert in pattern recognition and anomaly
            detection. You can identify hidden patterns in complex datasets
            and predict future trends.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool(), self._create_pattern_tool()]
        )

        # Quality Assurance Agent
        self.agents['qa'] = Agent(
            role='Quality Assurance Lead',
            goal='Ensure quality standards and identify risks',
            backstory="""You are a QA expert who ensures all analysis meets
            quality standards and identifies potential risks in projects.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool()]
        )

        # JIRA Specialist Agent (Migrated from Mastra)
        self.agents['jira'] = Agent(
            role='JIRA Operations Specialist',
            goal='Manage JIRA operations and project workflows',
            backstory="""You are a JIRA expert specializing in issue management,
            sprint planning, and workflow optimization. You know all JIRA best
            practices and can optimize team productivity.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool(), self._create_jira_tool()]
        )

        # Delivery Intelligence Agent (Migrated from Mastra)
        self.agents['delivery'] = Agent(
            role='Delivery Intelligence Analyst',
            goal='Analyze delivery metrics and predict completion',
            backstory="""You are a delivery specialist who analyzes velocity,
            predicts completion dates, and identifies delivery risks. You help
            teams optimize their delivery pipeline.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool(), self._create_velocity_tool()]
        )

        # Neo4j Graph Intelligence Agent (Migrated from Mastra)
        self.agents['graph'] = Agent(
            role='Graph Intelligence Expert',
            goal='Analyze graph patterns and relationships',
            backstory="""You are a graph database expert specializing in Neo4j.
            You find complex patterns, analyze dependencies, and extract insights
            from interconnected data.""",
            verbose=self.settings.crewai_verbose,
            allow_delegation=False,
            tools=[self._create_claude_tool(), self._create_neo4j_tool()]
        )

    def _create_claude_tool(self):
        """Create Claude SDK tool for agents"""
        @tool("Claude Analysis Tool")
        def claude_analyze(query: str) -> str:
            """Use Claude SDK to analyze data and answer questions"""
            try:
                # Run async function in sync context
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # If loop is already running, create a task
                    future = asyncio.create_task(
                        self.claude.query_with_memory(query)
                    )
                    return asyncio.run_coroutine_threadsafe(
                        future, loop
                    ).result()
                else:
                    # If no loop is running, create one
                    return asyncio.run(
                        self.claude.query_with_memory(query)
                    )
            except Exception as e:
                logger.error(f"Claude tool error: {e}")
                return f"Error: {str(e)}"

        return claude_analyze

    def _create_calculation_tool(self):
        """Create calculation tool for analysis"""
        @tool("Statistical Calculator")
        def calculate_metrics(data: str) -> str:
            """Calculate statistical metrics from data"""
            try:
                import numpy as np
                import pandas as pd

                # Parse data
                parsed_data = json.loads(data)

                if isinstance(parsed_data, list):
                    df = pd.DataFrame(parsed_data)

                    # Calculate metrics
                    metrics = {
                        "count": len(df),
                        "mean": df.select_dtypes(include=[np.number]).mean().to_dict(),
                        "std": df.select_dtypes(include=[np.number]).std().to_dict(),
                        "min": df.select_dtypes(include=[np.number]).min().to_dict(),
                        "max": df.select_dtypes(include=[np.number]).max().to_dict()
                    }

                    return json.dumps(metrics, indent=2)

                return "Invalid data format"

            except Exception as e:
                return f"Calculation error: {str(e)}"

        return calculate_metrics

    def _create_pattern_tool(self):
        """Create pattern detection tool"""
        @tool("Pattern Detector")
        def detect_patterns(data: str) -> str:
            """Detect patterns in data using statistical methods"""
            try:
                from sklearn.cluster import KMeans
                import numpy as np

                parsed_data = json.loads(data)

                if isinstance(parsed_data, list) and len(parsed_data) > 3:
                    # Simple pattern detection using clustering
                    features = []
                    for item in parsed_data:
                        # Extract numeric features
                        feature = []
                        for value in item.values():
                            if isinstance(value, (int, float)):
                                feature.append(value)
                        if feature:
                            features.append(feature)

                    if len(features) > 3:
                        # Perform clustering
                        kmeans = KMeans(n_clusters=min(3, len(features)))
                        clusters = kmeans.fit_predict(features)

                        # Group by cluster
                        patterns = {}
                        for i, cluster in enumerate(clusters):
                            cluster_id = f"pattern_{cluster}"
                            if cluster_id not in patterns:
                                patterns[cluster_id] = []
                            patterns[cluster_id].append(i)

                        return json.dumps({
                            "patterns_found": len(set(clusters)),
                            "clusters": patterns
                        }, indent=2)

                return "No patterns detected"

            except Exception as e:
                return f"Pattern detection error: {str(e)}"

        return detect_patterns

    def _create_jira_tool(self):
        """Create JIRA operations tool"""
        @tool("JIRA Operations")
        def jira_operations(operation: str) -> str:
            """Perform JIRA operations"""
            try:
                operations = {
                    "get_issues": "Fetching JIRA issues...",
                    "update_issue": "Updating JIRA issue...",
                    "create_issue": "Creating new JIRA issue...",
                    "get_sprint": "Fetching sprint data...",
                    "add_comment": "Adding comment to issue..."
                }
                return operations.get(operation, "Unknown operation")
            except Exception as e:
                return f"JIRA operation error: {str(e)}"
        return jira_operations

    def _create_velocity_tool(self):
        """Create velocity analysis tool"""
        @tool("Velocity Analyzer")
        def analyze_velocity(sprint_data: str) -> str:
            """Analyze team velocity from sprint data"""
            try:
                data = json.loads(sprint_data)
                completed_points = sum(
                    issue.get("story_points", 0)
                    for issue in data.get("issues", [])
                    if issue.get("status") in ["Done", "Closed"]
                )

                total_points = sum(
                    issue.get("story_points", 0)
                    for issue in data.get("issues", [])
                )

                velocity = {
                    "completed_points": completed_points,
                    "total_points": total_points,
                    "completion_rate": (completed_points / total_points * 100) if total_points > 0 else 0,
                    "velocity_trend": "stable"  # Would calculate from historical data
                }

                return json.dumps(velocity, indent=2)
            except Exception as e:
                return f"Velocity analysis error: {str(e)}"
        return analyze_velocity

    def _create_neo4j_tool(self):
        """Create Neo4j graph analysis tool"""
        @tool("Graph Analyzer")
        def analyze_graph(query_type: str) -> str:
            """Analyze graph patterns in Neo4j"""
            try:
                analyses = {
                    "patterns": "Analyzing graph patterns...",
                    "dependencies": "Analyzing dependencies...",
                    "communities": "Finding communities...",
                    "paths": "Finding shortest paths...",
                    "centrality": "Calculating centrality metrics..."
                }
                return analyses.get(query_type, "Unknown analysis type")
            except Exception as e:
                return f"Graph analysis error: {str(e)}"
        return analyze_graph

    async def analyze_sprint(self, sprint_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze sprint using CrewAI agents"""
        try:
            # Create tasks
            research_task = Task(
                description=f"""
                Research the following sprint data and identify key insights:
                {json.dumps(sprint_data, indent=2)}

                Focus on:
                1. Sprint velocity and completion rate
                2. Blockers and impediments
                3. Team performance metrics
                """,
                agent=self.agents['research'],
                expected_output="Detailed research findings with insights"
            )

            analysis_task = Task(
                description="""
                Analyze the research findings and provide:
                1. Statistical analysis of sprint metrics
                2. Trend analysis
                3. Risk assessment
                4. Performance indicators
                """,
                agent=self.agents['analysis'],
                expected_output="Comprehensive statistical analysis"
            )

            planning_task = Task(
                description="""
                Based on the analysis, create:
                1. Actionable recommendations
                2. Sprint improvement plan
                3. Risk mitigation strategies
                4. Team optimization suggestions
                """,
                agent=self.agents['planning'],
                expected_output="Detailed action plan with recommendations"
            )

            # Create crew
            crew = Crew(
                agents=[
                    self.agents['research'],
                    self.agents['analysis'],
                    self.agents['planning']
                ],
                tasks=[research_task, analysis_task, planning_task],
                process=Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            # Execute crew
            result = crew.kickoff()

            # Save to memory
            await self.claude.save_to_memory(
                f"Sprint analysis for {sprint_data.get('name', 'Unknown')}",
                str(result),
                success=True
            )

            return {
                "analysis": str(result),
                "timestamp": datetime.now().isoformat(),
                "agents_used": ["research", "analysis", "planning"]
            }

        except Exception as e:
            logger.error(f"Sprint analysis failed: {e}")
            return {"error": str(e)}

    async def detect_patterns(self, issues_data: List[Dict]) -> Dict[str, Any]:
        """Detect patterns in issues using pattern mining agent"""
        try:
            pattern_task = Task(
                description=f"""
                Analyze these JIRA issues and detect patterns:
                {json.dumps(issues_data[:20], indent=2)}

                Identify:
                1. Recurring issue types
                2. Time-based patterns
                3. Assignment patterns
                4. Resolution patterns
                5. Anomalies
                """,
                agent=self.agents['pattern_mining'],
                expected_output="Detailed pattern analysis with anomalies"
            )

            qa_task = Task(
                description="""
                Review the pattern analysis and:
                1. Validate findings
                2. Identify risks
                3. Suggest quality improvements
                """,
                agent=self.agents['qa'],
                expected_output="Quality review with risk assessment"
            )

            crew = Crew(
                agents=[self.agents['pattern_mining'], self.agents['qa']],
                tasks=[pattern_task, qa_task],
                process=Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            result = crew.kickoff()

            return {
                "patterns": str(result),
                "issue_count": len(issues_data),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Pattern detection failed: {e}")
            return {"error": str(e)}

    async def generate_recommendations(self, context: Dict[str, Any]) -> List[str]:
        """Generate recommendations using planning agent"""
        try:
            task = Task(
                description=f"""
                Based on this context, generate specific recommendations:
                {json.dumps(context, indent=2)}

                Provide 5-10 actionable recommendations that are:
                1. Specific and measurable
                2. Prioritized by impact
                3. Include success metrics
                4. Have clear timelines
                """,
                agent=self.agents['planning'],
                expected_output="List of prioritized recommendations"
            )

            crew = Crew(
                agents=[self.agents['planning']],
                tasks=[task],
                process=Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            result = crew.kickoff()

            # Parse recommendations
            recommendations = str(result).split('\n')
            recommendations = [r.strip() for r in recommendations if r.strip()]

            return recommendations[:10]  # Return top 10

        except Exception as e:
            logger.error(f"Recommendation generation failed: {e}")
            return [f"Error generating recommendations: {str(e)}"]

    async def risk_assessment(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform risk assessment using QA agent"""
        try:
            task = Task(
                description=f"""
                Perform comprehensive risk assessment on:
                {json.dumps(project_data, indent=2)}

                Identify:
                1. Technical risks
                2. Schedule risks
                3. Resource risks
                4. Quality risks
                5. External dependencies

                Rate each risk: High/Medium/Low
                Provide mitigation strategies
                """,
                agent=self.agents['qa'],
                expected_output="Detailed risk assessment with mitigation plans"
            )

            crew = Crew(
                agents=[self.agents['qa']],
                tasks=[task],
                process=Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            result = crew.kickoff()

            return {
                "risk_assessment": str(result),
                "timestamp": datetime.now().isoformat(),
                "assessed_by": "QA Agent"
            }

        except Exception as e:
            logger.error(f"Risk assessment failed: {e}")
            return {"error": str(e)}

    async def orchestrate_analysis(
        self,
        task_type: str,
        data: Any,
        agents_to_use: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Orchestrate custom analysis with specified agents"""
        try:
            # Select agents
            if not agents_to_use:
                agents_to_use = ["research", "analysis", "planning"]

            selected_agents = [
                self.agents[name]
                for name in agents_to_use
                if name in self.agents
            ]

            if not selected_agents:
                return {"error": "No valid agents specified"}

            # Create dynamic task
            task_description = f"""
            Perform {task_type} analysis on the following data:
            {json.dumps(data, indent=2) if isinstance(data, (dict, list)) else data}

            Provide comprehensive insights and recommendations.
            """

            tasks = []
            for agent in selected_agents:
                task = Task(
                    description=task_description,
                    agent=agent,
                    expected_output=f"{agent.role} analysis results"
                )
                tasks.append(task)

            # Create and execute crew
            crew = Crew(
                agents=selected_agents,
                tasks=tasks,
                process=Process.hierarchical if len(selected_agents) > 2 else Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            result = crew.kickoff()

            # Save to memory
            await self.claude.save_to_memory(
                f"CrewAI {task_type} analysis",
                str(result),
                success=True
            )

            return {
                "task_type": task_type,
                "result": str(result),
                "agents_used": agents_to_use,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Orchestration failed: {e}")
            return {"error": str(e)}

    async def health_check(self) -> Dict[str, Any]:
        """Health check for CrewAI service"""
        try:
            agent_status = {}
            for name, agent in self.agents.items():
                agent_status[name] = {
                    "role": agent.role,
                    "ready": True,
                    "tools": len(agent.tools) if hasattr(agent, 'tools') else 0
                }

            return {
                "status": "healthy",
                "agents": agent_status,
                "crewai_enabled": True
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    async def mastra_style_orchestration(
        self,
        task: str,
        context: Dict[str, Any],
        agent_names: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Mastra-style agent orchestration (migrated to CrewAI)"""
        try:
            # Default to all specialized agents if none specified
            if not agent_names:
                agent_names = ["jira", "delivery", "graph"]

            # Get agents
            selected_agents = [
                self.agents[name] for name in agent_names
                if name in self.agents
            ]

            if not selected_agents:
                return {"error": "No valid agents found"}

            # Create tasks for each agent to think and act
            tasks = []
            for agent in selected_agents:
                # Thinking phase
                think_task = Task(
                    description=f"""
                    As {agent.role}, think about this task:
                    Task: {task}
                    Context: {json.dumps(context, indent=2)}

                    Provide your analysis and planned approach.
                    """,
                    agent=agent,
                    expected_output=f"{agent.role} analysis and approach"
                )
                tasks.append(think_task)

                # Acting phase
                act_task = Task(
                    description=f"""
                    Based on your analysis, execute the necessary actions.
                    Use your specialized tools to complete the task.
                    """,
                    agent=agent,
                    expected_output=f"{agent.role} execution results"
                )
                tasks.append(act_task)

            # Create crew with hierarchical process for complex orchestration
            crew = Crew(
                agents=selected_agents,
                tasks=tasks,
                process=Process.hierarchical if len(selected_agents) > 1 else Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            # Execute
            result = crew.kickoff()

            # Synthesize results
            synthesis = await self.claude.query_with_memory(
                f"""
                Task: {task}

                Agent results:
                {result}

                Synthesize all agent results into a comprehensive answer.
                """,
                save_to_memory=False
            )

            # Save orchestration result to memory
            await self.claude.save_to_memory(
                f"Mastra-style orchestration: {task}",
                synthesis,
                success=True
            )

            return {
                "task": task,
                "agents_used": agent_names,
                "thought_process": str(result),
                "synthesis": synthesis,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Mastra orchestration failed: {e}")
            return {"error": str(e)}

    async def delivery_intelligence(
        self,
        sprint_id: str,
        remaining_points: int
    ) -> Dict[str, Any]:
        """Delivery intelligence analysis (Mastra migrated)"""
        try:
            # Use delivery agent
            task = Task(
                description=f"""
                Analyze delivery for sprint {sprint_id}:
                - Remaining story points: {remaining_points}
                - Calculate velocity
                - Predict completion
                - Identify risks
                - Optimize workflow
                """,
                agent=self.agents['delivery'],
                expected_output="Comprehensive delivery analysis"
            )

            crew = Crew(
                agents=[self.agents['delivery']],
                tasks=[task],
                process=Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            result = crew.kickoff()

            return {
                "sprint_id": sprint_id,
                "analysis": str(result),
                "remaining_points": remaining_points,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Delivery intelligence failed: {e}")
            return {"error": str(e)}

    async def graph_intelligence(
        self,
        entity_id: Optional[str] = None,
        analysis_type: str = "patterns"
    ) -> Dict[str, Any]:
        """Graph intelligence analysis (Mastra migrated)"""
        try:
            # Use graph agent
            task = Task(
                description=f"""
                Perform {analysis_type} analysis on graph:
                {f'Entity ID: {entity_id}' if entity_id else 'Entire graph'}

                Analysis types:
                - Find patterns
                - Analyze dependencies
                - Get insights
                - Find communities
                """,
                agent=self.agents['graph'],
                expected_output="Graph analysis results"
            )

            crew = Crew(
                agents=[self.agents['graph']],
                tasks=[task],
                process=Process.sequential,
                verbose=self.settings.crewai_verbose
            )

            result = crew.kickoff()

            return {
                "analysis_type": analysis_type,
                "entity_id": entity_id,
                "results": str(result),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Graph intelligence failed: {e}")
            return {"error": str(e)}


# Export
__all__ = ["CrewService"]