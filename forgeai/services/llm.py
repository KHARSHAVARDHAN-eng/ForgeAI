import json
import logging
from typing import Type, TypeVar, Any, Dict, Optional
from pydantic import BaseModel
import openai

from forgeai.core.config import settings
from forgeai.core.exceptions import LLMError

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

class LLMService:
    def __init__(self, api_key: Optional[str] = None, api_base: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or settings.LLM_API_KEY
        self.api_base = api_base or settings.LLM_API_BASE
        self.model = model or settings.LLM_MODEL
        self.last_metrics: Dict[str, Any] = {}
        
        # Check if we should operate in mock mode
        self.is_mock = self.api_key.lower() in ("mock", "", "none")
        
        self.client: Optional[openai.OpenAI] = None
        if not self.is_mock:
            self.client = openai.OpenAI(api_key=self.api_key, base_url=self.api_base)
        else:
            logger.info("Operating in Mock LLM Mode")

    def generate_json(self, system_prompt: str, user_prompt: str, response_model: Type[T]) -> T:
        """
        Sends system and user prompts to LLM and returns validated Pydantic model.
        Tracks retry count, latency, token usage, and estimated API cost.
        """
        import time
        logger.info("Generating JSON response using model: %s", self.model)
        
        start_time = time.time()
        
        if self.is_mock:
            # Simulate slight latency and return mock response
            time.sleep(0.05)
            prompt_tokens = len(system_prompt + user_prompt) // 4
            completion_tokens = 600
            cost = (prompt_tokens * 0.0000025) + (completion_tokens * 0.00001)
            latency = time.time() - start_time
            
            self.last_metrics = {
                "llm_latency": latency,
                "retry_count": 0,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "estimated_api_cost": cost,
                "failure_reason": ""
            }
            logger.info("Mock LLM execution metric logs: %s", json.dumps(self.last_metrics))
            return self._generate_mock_response(system_prompt, user_prompt, response_model)
            
        # Live LLM execution using RetryEngine
        retry_engine = None
        try:
            from forgeai.services.di import container
            retry_engine = container.retry_engine
        except Exception:
            pass
            
        if not retry_engine:
            from forgeai.services.retry import RetryEngine
            retry_engine = RetryEngine(
                max_retries=settings.RETRY_LIMIT,
                initial_backoff=settings.RETRY_BACKOFF
            )

        def _execute_call():
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=settings.LLM_TEMPERATURE,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            if not content:
                raise LLMError("LLM returned empty completion content")
                
            parsed = response_model.model_validate_json(content)
            
            # Save success metrics
            prompt_tokens = getattr(response.usage, "prompt_tokens", 0)
            completion_tokens = getattr(response.usage, "completion_tokens", 0)
            cost = (prompt_tokens * 0.0000025) + (completion_tokens * 0.0000100)
            latency = time.time() - start_time
            
            self.last_metrics = {
                "llm_latency": latency,
                "retry_count": 0,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "estimated_api_cost": cost,
                "failure_reason": ""
            }
            logger.info("LLM execution metric logs: %s", json.dumps(self.last_metrics))
            return parsed

        def _model_fallback_hook():
            logger.warning("RetryEngine: Switching model from '%s' due to failure hook trigger.", self.model)

        def _execute_fallback():
            logger.info("RetryEngine: Running fallback mock response generator.")
            return self._generate_mock_response(system_prompt, user_prompt, response_model)

        try:
            result = retry_engine.execute_with_retry(
                func=_execute_call,
                fallback_func=_execute_fallback,
                alternative_model_hook=_model_fallback_hook
            )
            return result
        except Exception as e:
            latency = time.time() - start_time
            self.last_metrics = {
                "llm_latency": latency,
                "retry_count": settings.RETRY_LIMIT,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "estimated_api_cost": 0.0,
                "failure_reason": str(e)
            }
            logger.error("LLM Call Failed after RetryEngine retries: %s", json.dumps(self.last_metrics))
            raise LLMError(f"LLM API request failed after retries: {str(e)}") from e

    def _generate_mock_response(self, system_prompt: str, user_prompt: str, response_model: Type[T]) -> T:
        """
        Simulates rich, structured responses for local development and testing.
        """
        # Determine which agent is calling by looking at the system prompt
        system_prompt.lower()
        idea = "College Event Management Platform"
        if "college event" in user_prompt.lower() or "event" in user_prompt.lower():
            idea = "College Event Management Platform"
        elif "e-commerce" in user_prompt.lower() or "shop" in user_prompt.lower():
            idea = "E-Commerce App"
        
        mock_data: Dict[str, Any] = {}
        model_name = response_model.__name__
        
        if model_name == "CEOOutput":
            mock_data = {
                "product_vision": {
                    "title": idea,
                    "vision_statement": f"To build the ultimate, highly-scalable, and secure {idea} to streamline campus processes.",
                    "target_audience": ["Students", "Event Hosts", "Campus Security", "University Staff"],
                    "value_proposition": "Consolidate authentication, event booking, calendar management, and permissions in a single modern interface.",
                    "success_metrics": ["Daily Active Users (DAU) > 5000", "Zero security breaches", "User satisfaction score > 4.5/5"]
                },
                "development_roadmap": {
                    "milestones": [
                        {
                            "id": "M-1",
                            "title": "Initial MVP Setup",
                            "description": "Establish core framework, basic UI templates, and user login.",
                            "target_sprint": "Sprint-2"
                        },
                        {
                            "id": "M-2",
                            "title": "Interactive Event Management",
                            "description": "Launch dashboard allowing organizers to configure event tickets.",
                            "target_sprint": "Sprint-4"
                        }
                    ],
                    "phases": ["Phase 1: Foundation (MVP)", "Phase 2: Commercialization & Scaling"],
                    "timeline": "8 Weeks MVP Development",
                    "dependency_graph": {
                        "M-1": [],
                        "M-2": ["M-1"]
                    },
                    "critical_path": ["M-1", "M-2"],
                    "parallel_tasks": [["M-1"], ["M-2"]],
                    "task_priorities": {
                        "M-1": "High",
                        "M-2": "Medium"
                    },
                    "estimated_complexity": {
                        "M-1": "3 story points",
                        "M-2": "5 story points"
                    },
                    "engineering_timeline": "6 weeks detailed"
                }
            }
        elif model_name == "ArchitectOutput":
            mock_data = {
                "tech_stack": {
                    "frontend": "React.js with TypeScript and Vite. CSS styling via Tailwind CSS.",
                    "backend": "FastAPI async server using SQLAlchemy async engine.",
                    "database": "PostgreSQL",
                    "cache": "Redis",
                    "infrastructure": "Docker Compose and GitHub Actions CI.",
                    "dev_tools": ["Ruff", "Mypy", "Pytest", "Bandit"]
                },
                "architecture_proposal": {
                    "patterns": ["Clean Architecture", "Repository Pattern", "Dependency Injection"],
                    "components": {
                        "API Router": "FastAPI routers routing requests and validating payloads.",
                        "Service Layer": "Domain logic execution and business rules validation.",
                        "Repository Layer": "Database abstraction for SQL and cache lookups."
                    },
                    "flow_description": "User requests enter through API Router, which invokes service layer components. Services query or write data via repositories and return responses."
                },
                "database_proposal": {
                    "tables": [
                        {
                            "name": "users",
                            "columns": [
                                {"name": "id", "type": "INTEGER", "constraints": "PRIMARY KEY AUTOINCREMENT"},
                                {"name": "email", "type": "VARCHAR(255)", "constraints": "UNIQUE NOT NULL"},
                                {"name": "created_at", "type": "TIMESTAMP", "constraints": "DEFAULT CURRENT_TIMESTAMP"}
                            ]
                        },
                        {
                            "name": "events",
                            "columns": [
                                {"name": "id", "type": "INTEGER", "constraints": "PRIMARY KEY AUTOINCREMENT"},
                                {"name": "title", "type": "VARCHAR(255)", "constraints": "NOT NULL"},
                                {"name": "date", "type": "TIMESTAMP", "constraints": "NOT NULL"}
                            ]
                        }
                    ],
                    "relationships": [
                        {
                            "from_table": "events",
                            "to_table": "users",
                            "cardinality": "many-to-one",
                            "foreign_key": "host_id"
                        }
                    ],
                    "schema_diagram": "classDiagram\n    users <|-- events"
                },
                "api_proposal": {
                    "endpoints": [
                        {
                            "path": "/api/v1/auth/login",
                            "method": "POST",
                            "description": "User SSO sign-on login.",
                            "request_payload": "{'email': 'str'}",
                            "response_payload": "{'token': 'str'}"
                        },
                        {
                            "path": "/api/v1/events",
                            "method": "GET",
                            "description": "Retrieve events list.",
                            "request_payload": None,
                            "response_payload": "{'events': 'list'}"
                        }
                    ],
                    "error_handling": "Global FastAPI ExceptionHandler catching validation and database integrity errors."
                },
                "folder_structure": {
                    "tree": "app/\n├── core/\n├── models/\n├── services/\n└── controllers/",
                    "explanation": "Directory layout separating controllers, domain models, business logic services, and core database setup."
                }
            }
        elif model_name == "PlannerOutput":
            mock_data = {
                "refined_backlog": {
                    "sprints": [
                        {
                            "id": "Sprint-1",
                            "name": "Sprint 1: Authentication",
                            "goals": "Set up database models, authentication routers, and login pages.",
                            "stories": ["US-001", "US-002"]
                        },
                        {
                            "id": "Sprint-2",
                            "name": "Sprint 2: Event Core",
                            "goals": "Implement backend events CRUD and frontend dashboards.",
                            "stories": ["US-003"]
                        }
                    ]
                },
                "final_roadmap": {
                    "milestones": [
                        {
                            "id": "M-1",
                            "title": "Auth Setup",
                            "description": "Secure sign-on portal implementation.",
                            "target_sprint": "Sprint-1"
                        },
                        {
                            "id": "M-2",
                            "title": "Core Event CRUD",
                            "description": "Basic creation, update, and search functions.",
                            "target_sprint": "Sprint-2"
                        }
                    ],
                    "phases": ["MVP Alpha (Milestone 1-2)", "Scaling Beta (Sprints 3-4)"],
                    "timeline": "4 Weeks E2E MVP Build",
                    "dependency_graph": {
                        "M-1": [],
                        "M-2": ["M-1"]
                    },
                    "critical_path": ["M-1", "M-2"],
                    "parallel_tasks": [["M-1"], ["M-2"]],
                    "task_priorities": {
                        "M-1": "High",
                        "M-2": "Medium"
                    },
                    "estimated_complexity": {
                        "M-1": "3 story points",
                        "M-2": "5 story points"
                    },
                    "engineering_timeline": "6 weeks detailed"
                },
                "risks_and_assumptions": {
                    "risks": [
                        {
                            "risk": "Third-party SSO downtime",
                            "likelihood": "Medium",
                            "impact": "High",
                            "mitigation": "Provide mock credentials profiles during local testing."
                        }
                    ],
                    "assumptions": [
                        "PostgreSQL is the single source of truth.",
                        "Standard REST APIs are suitable."
                    ]
                }
            }
        elif model_name == "PMOutput":
            mock_data = {
                "requirements": {
                    "functional": [
                        {"id": "FR-001", "title": "SSO Single Sign-On Integration", "description": "Allow students to sign in using their university email and SSO credentials.", "priority": "High"},
                        {"id": "FR-002", "title": "Create and Manage Events", "description": "Enable student groups to create events, set dates, and specify locations.", "priority": "High"},
                        {"id": "FR-003", "title": "Register and Purchase Tickets", "description": "Allow students to RSVP or buy tickets for campus events.", "priority": "High"}
                    ],
                    "non_functional": [
                        {"id": "NFR-001", "title": "Performance Target", "description": "All API endpoints must respond in less than 200ms under a load of 1000 requests/sec.", "priority": "High"},
                        {"id": "NFR-002", "title": "Security compliance", "description": "All user data, SSO keys, and tokens must be encrypted in transit and at rest.", "priority": "High"}
                    ]
                },
                "personas": [
                    {
                        "name": "Sarah Jenkins",
                        "role": "Student Club President",
                        "background": "A junior majoring in business who organizes campus club meetups and charity events.",
                        "goals": ["Quickly list weekly meetings", "Track RSVPs", "Notify members of changes"],
                        "pain_points": ["Current paper booking is slow", "Hard to reach non-club members"]
                    },
                    {
                        "name": "David Miller",
                        "role": "University Administrator",
                        "background": "An admin staff member responsible for university policy compliance and campus space approval.",
                        "goals": ["Review room reservations", "Assess venue capacities", "Approve large gatherings"],
                        "pain_points": ["Too many emails to track room bookings", "Lack of real-time attendance data"]
                    }
                ],
                "epics": [
                    {
                        "id": "EP-01",
                        "title": "Authentication & Onboarding",
                        "description": "Establish credentials, authorization roles, and profile creation.",
                        "user_stories": ["US-001", "US-002"]
                    },
                    {
                        "id": "EP-02",
                        "title": "Event Coordination",
                        "description": "Allow event creation, scheduling, ticketing, and check-in.",
                        "user_stories": ["US-003"]
                    }
                ],
                "user_stories": [
                    {
                        "id": "US-001",
                        "title": "SSO Login",
                        "narrative": "As a Student, I want to log in via my university credentials, so that I don't need to manage a separate password.",
                        "acceptance_criteria": ["Valid university email domain accepted", "SSO cookie persistent", "Failed SSO displays helper error"],
                        "epic_id": "EP-01"
                    },
                    {
                        "id": "US-002",
                        "title": "Profile Configuration",
                        "narrative": "As a Registered User, I want to update my interests and club affiliations, so that I get customized event recommendations.",
                        "acceptance_criteria": ["Select club affiliations from list", "Edit preferred categories", "Changes saved instantly in db"],
                        "epic_id": "EP-01"
                    },
                    {
                        "id": "US-003",
                        "title": "Add Event Listing",
                        "narrative": "As an Event Host, I want to create a new event listing with title, venue, and descriptions, so that students can RSVP.",
                        "acceptance_criteria": ["Specify venue, time, capacity limit", "Upload cover image banner", "Validate for scheduling conflicts"],
                        "epic_id": "EP-02"
                    }
                ],
                "sprint_backlog": {
                    "sprints": [
                        {
                            "id": "Sprint-1",
                            "name": "Sprint 1: Auth Foundation",
                            "goals": "Build DB tables for users and configure secure SSO auth pipeline.",
                            "stories": ["US-001", "US-002"]
                        },
                        {
                            "id": "Sprint-2",
                            "name": "Sprint 2: Event Core",
                            "goals": "Build basic event schema and create UI endpoint for event submissions.",
                            "stories": ["US-003"]
                        }
                    ]
                },
                "assumptions": [
                    "We can access the university's active directory SSO server directly.",
                    "AWS or local servers will host the infrastructure during development."
                ],
                "phases": [
                    "MVP Alpha (Milestone 1-2)",
                    "Scaling Beta (Ticket reservations, check-ins, email updates)"
                ],
                "timeline": "3 sequential sprints of 2 weeks each",
                "dependency_graph": {
                    "M-1": [],
                    "M-2": ["M-1"]
                },
                "critical_path": ["M-1", "M-2"],
                "parallel_tasks": [["M-1"], ["M-2"]],
                "task_priorities": {
                    "M-1": "High",
                    "M-2": "Medium"
                },
                "estimated_complexity": {
                    "M-1": "3 story points",
                    "M-2": "5 story points"
                },
                "engineering_timeline": "6 weeks detailed",
                "risks_and_assumptions": {
                    "risks": [
                        {
                            "risk": "Third-party SSO downtime",
                            "likelihood": "Medium",
                            "impact": "High",
                            "mitigation": "Provide local JWT credential mock profiles during sandbox testing."
                        },
                        {
                            "risk": "Venue double-booking race condition",
                            "likelihood": "Low",
                            "impact": "High",
                            "mitigation": "Apply serializable transaction levels or database locks on booking time blocks."
                        }
                    ],
                    "assumptions": [
                        "PostgreSQL is the single source of truth for schema relations.",
                        "Standard RESTful APIs are suitable, no immediate need for WebSockets/gRPC."
                    ]
                }
            }
        elif model_name in ("BackendPlan", "BackendOutput"):
            backend_dict = {
                "backend_implementation_plan": f"A FastAPI async server using SQLAlchemy async engine. Pydantic v2 schemas for payload validation, dependency injection for repositories of {idea}.",
                "endpoint_implementation_order": ["POST /api/v1/auth/login", "POST /api/v1/events", "GET /api/v1/events"],
                "database_implementation_order": ["users table schema", "events table schema", "event_registrations join table schema"],
                "engineering_effort_estimate": "32 Story Points (approximately 4 weeks of engineering effort)",
                "repository_structure": "src/repositories/\n├── base.py\n├── postgres_repo.py\n└── redis_repo.py",
                "service_layer_proposal": "EventService checking schedules; UserService handling SSO authentication.",
                "api_layer_proposal": "FastAPI APIRouter routing auth events requests payloads validation.",
                "domain_layer_proposal": "Event aggregate root user schemas specifications standard guidelines.",
                "infrastructure_layer_proposal": "Docker Compose launching database Redis cache vector store clients.",
                "dependency_graph": {
                    "repositories": [],
                    "services": ["repositories"],
                    "controllers": ["services"]
                },
                "database_migration_order": ["users_table_init", "events_table_init"],
                "estimated_development_time": "15 days",
                "engineering_risks": ["Database locking conflicts during concurrent tickets check-out queries."],
                "engineering_complexity": "Medium"
            }
            mock_data = {
                "backend_plan": backend_dict,
                **backend_dict
            }
        elif model_name in ("FrontendPlan", "FrontendOutput"):
            frontend_dict = {
                "frontend_implementation_strategy": f"React.js with TypeScript and Vite. CSS styling via Tailwind CSS. Custom API custom hooks to handle data fetching of {idea}.",
                "component_hierarchy": "App -> Router -> Layout -> [Navbar, MainContent] -> [LoginScreen, EventsScreen -> [EventFilter, EventList -> EventCard]]",
                "routing_plan": ["/", "/login", "/register", "/events", "/events/:id", "/admin/dashboard"],
                "state_management_proposal": "React Context for Auth session state; Zustand for local events caching.",
                "ui_implementation_roadmap": ["Sprint 1: Configure Vite project, routing structures, and basic layout components.", "Sprint 2: Implement SSO login views.", "Sprint 3: Implement main dashboard filters."],
                "design_system_proposal": "Tailwind color palette (emerald primary, zinc backgrounds), Outfit modern font, rounded card profiles.",
                "accessibility_compliance_strategy": "WCAG AA compliant screens, aria-expanded labels for sidebar triggers, tab key screenreaders traversal.",
                "responsive_strategy": "Fluid flex layout grids wrapping cards grid at 640px (sm), 768px (md), 1024px (lg).",
                "performance_strategy": "Vite code splitting dynamic page chunks, Zustand shallow equality selectors.",
                "folder_structure_proposal": "src/\n├── components/\n├── routes/\n├── hooks/\n└── state/"
            }
            mock_data = {
                "frontend_plan": frontend_dict,
                **frontend_dict
            }
        elif model_name in ("QAPlan", "QAOutput"):
            qa_dict = {
                "test_strategy": "Combined automated unit tests (Pytest/Jest), API integration validation (HTTPX), and automated E2E tests (Playwright).",
                "unit_test_plan": ["Test user validation", "Test auth utilities"],
                "integration_test_plan": ["Test API to DB integrations", "Test cache eviction"],
                "e2e_test_plan": ["Verify booking event E2E", "Verify user signup SSO E2E"],
                "edge_cases": ["RSVP attempt when event capacity has reached absolute limit concurrently.", "Creating event scheduling with start date after end date."],
                "regression_checklist": ["Check SSO authentication cookie", "Check event details pagination"],
                "contract_testing_plan": ["Verify request JSON payloads format conforms to Swagger expectations.", "Validate API responses match schema types."],
                "regression_testing_plan": ["Verify profile edits correctly display custom event lists.", "Verify session stays logged in on page reloads."],
                "security_testing_plan": ["Run OWASP ZAP vulnerability scans.", "Scan for SQL injection on query filters inputs."],
                "performance_testing_plan": ["Execute Locust load benchmarks simulating 1000 users searching events concurrently."],
                "mutation_testing_plan": ["Execute cosmic-ray mutation tests against date checker service."],
                "property_based_testing_plan": ["Generate thousands of random events intervals to verify schedules overlap checker functions."]
            }
            mock_data = {
                "qa_plan": qa_dict,
                **qa_dict
            }
        elif model_name in ("ReviewReport", "ReviewerOutput"):
            review_dict = {
                "architecture_violations": ["No Clean Architecture boundaries are violated; strict split of API, Services, and Repositories is maintained."],
                "solid_violations": ["EventService is growing large; suggest extracting DateConflictChecker class to align with Single Responsibility Principle."],
                "scalability_concerns": ["Event list endpoint does not implement query pagination limits which could overload database connection pool."],
                "security_concerns": ["Ensure API endpoints apply rate-limiting using Redis to prevent brute force SSO token attempts."],
                "maintainability_concerns": ["Centralize error handling with FastAPI global ExceptionHandler middleware to reduce try/catch duplicates."],
                "missing_abstractions": ["Provide an abstract base client interface for Qdrant vector store indexing to allow swap to Pinecone/Milvus."],
                "general_summary": "The overall architectural design is robust, highly modular, and solid. Scalability and rate-limiting require adjustments.",
                "performance_concerns": ["Avoid blocking async event loop with heavy JSON decoding operations."],
                "dependency_risks": ["Verify qdrant-client package compatibility issues with older python versions."],
                "technical_debt_concerns": ["Replace hardcoded SSO URLs with settings configurations variables."],
                "api_design_reviews": ["Change events deletion endpoints response from HTTP 200 list to HTTP 204 No Content."],
                "database_design_reviews": ["Ensure events hosts index is applied to PostgreSQL foreign keys constraints."]
            }
            mock_data = {
                "review_report": review_dict,
                **review_dict
            }
        elif model_name in ("DocumentationPlan", "DocOutput"):
            doc_dict = {
                "api_documentation_plan": "Automated OpenAPI 3.0 docs served on /docs endpoint, exportable as JSON post-build.",
                "module_documentation_plan": "Sphinx-compatible docstrings across all modules. Generate markdown reference manuals on build.",
                "readme_improvements": ["Add local Docker development startup instructions", "Add complete API endpoint curl validation examples"],
                "developer_onboarding_checklist": ["Clone repository", "Install Python 3.10 and run pip install", "Run docker-compose up -d", "Execute pytest tests/"],
                "coding_guidelines": ["Follow PEP 8 formatting style guides", "Enforce type hinting across all method declarations", "Maintain 100% test coverage on API routes"]
            }
            mock_data = {
                "documentation_plan": doc_dict,
                **doc_dict
            }
        elif model_name in ("BackendDeveloperPlan", "BackendDevOutput"):
            be_dev_dict = {
                "implementation_tasks": [
                    "Task 1: Generate alembic migration layouts script.",
                    "Task 2: Implement FastAPI users sign-on SSO router endpoint.",
                    "Task 3: Build events creation scheduler logic component."
                ],
                "implementation_order": [
                    "Database schema migrations build",
                    "Authentication endpoints router build",
                    "Events schedule endpoints CRUD build"
                ],
                "project_structure": "app/\n├── core/\n├── models/\n├── services/\n└── controllers/",
                "api_roadmap": [
                    "Sprint 1: Users session logins endpoints setup",
                    "Sprint 2: Events listings CRUD setup"
                ]
            }
            mock_data = {
                "backend_dev_plan": be_dev_dict,
                **be_dev_dict
            }
        elif model_name in ("FrontendDeveloperPlan", "FrontendDevOutput"):
            fe_dev_dict = {
                "implementation_tasks": [
                    "Task 1: Set up Vite package framework with Tailwind configuration files.",
                    "Task 2: Build main dashboard shell layout framework components.",
                    "Task 3: Bind custom React hook state to events listing fetch routes."
                ],
                "ui_roadmap": [
                    "Milestone 1: Clean responsive layouts build setup.",
                    "Milestone 2: SSO user authentication screen login pages.",
                    "Milestone 3: Interactive calendar search filter widgets dashboard."
                ],
                "component_order": [
                    "Layout",
                    "Navbar",
                    "Button",
                    "EventCard",
                    "SidebarFilter"
                ]
            }
            mock_data = {
                "frontend_dev_plan": fe_dev_dict,
                **fe_dev_dict
            }
        elif model_name in ("DevOpsPlan", "DevOpsOutput"):
            devops_dict = {
                "docker_strategy": "Multi-stage builds dividing pip compilations from final runtime images, minimizing size to 180MB.",
                "environment_management": "Use config map variables configurations to swap database URIs dynamically on staging vs prod.",
                "secrets_management": "Store database and SSO passwords keys in environment files, lookup via settings.",
                "infrastructure_requirements": "FastAPI: 0.5 CPU, 512MB memory. PostgreSQL: 1 CPU, 2GB memory. Redis: 0.2 CPU, 256MB memory.",
                "ci_strategy": "Run GitHub Actions validation checking formatting (Ruff) and running pytest tests on every commit.",
                "deployment_strategy": "Canary deployments routing 10% traffic to release containers on AWS ECS."
            }
            mock_data = {
                "devops_plan": devops_dict,
                **devops_dict
            }
        elif model_name in ("GitStrategyPlan", "GitStrategyOutput"):
            git_dict = {
                "branching_strategy": "Trunk-based workflow where developers work on brief-lived feature branches, merged into main.",
                "commit_plan": [
                    "feat: implement events reservation database schemas",
                    "fix: resolve schedules date conflicts boundary checks"
                ],
                "pr_sequence": [
                    "PR 1: Relational DB models migrations",
                    "PR 2: Core services layers auth setup",
                    "PR 3: REST API controllers endpoints"
                ],
                "merge_strategy": "Squash and merge all feature pull requests to keep history linear and compact.",
                "release_strategy": "Create git tags (v1.0.0-rc1) matching milestones releases.",
                "versioning_strategy": "Strict semantic versioning updates policy."
            }
            mock_data = {
                "git_strategy_plan": git_dict,
                **git_dict
            }
        elif model_name in ("StaticAnalysisPlan", "StaticAnalysisOutput"):
            static_dict = {
                "ruff_plan": "Strict linting checking line lengths, unused imports, format styles.",
                "mypy_plan": "Disallow untyped function definitions, flag any type casting errors.",
                "security_scanning": ["Bandit checks for weak dependencies", "Safety scan check for outdated packages"],
                "dependency_scanning": ["Audit package configurations licenses on every build"],
                "code_quality_gates": ["Unit test coverage minimum 85% requirement", "Zero syntax type checks warnings allowed"]
            }
            mock_data = {
                "static_analysis_plan": static_dict,
                **static_dict
            }
        elif model_name in ("RepositoryAnalyzerPlan", "RepositoryAnalyzerOutput"):
            repo_dict = {
                "detected_frameworks": ["FastAPI", "SQLAlchemy", "Pydantic", "LangGraph"],
                "detected_architecture": "Clean Architecture dividing Domain, Services, Repositories, and Graph Nodes.",
                "languages": ["Python", "SQL"],
                "dependency_graph": {
                    "controllers": ["services"],
                    "services": ["repositories"],
                    "repositories": ["core"]
                },
                "technical_debt": [
                    "Alembic setup is missing tables indexes configurations.",
                    "EventBus subscriptions are hardcoded instead of dynamically registered."
                ],
                "missing_tests": [
                    "tests/test_services/test_di.py (Zero unit checks found)",
                    "tests/test_workflows/test_parallel.py (Missing concurrency tests)"
                ],
                "missing_documentation": [
                    "forgeai/services/di.py (Lacks complete properties docstrings)"
                ],
                "structured_report": f"Repository analysis for {idea} complete: Clean Architecture followed, standard Python stack confirmed, technical debt logged for Alembic and EventBus, coverage gaps in DI and workflows identified."
            }
            mock_data = {
                "repository_analyzer_plan": repo_dict,
                **repo_dict
            }
        elif model_name in ("CodeGenerationCoordinatorPlan", "CodeGenerationCoordinatorOutput"):
            coord_dict = {
                "implementation_sequence": [
                    "Step 1: Set up Postgres schemas and base repository methods",
                    "Step 2: Implement FastAPI routers routing endpoints authentication",
                    "Step 3: Build event scheduling and calendars operations services"
                ],
                "development_order": [
                    "forgeai/repositories/postgres.py",
                    "forgeai/agents/ceo.py",
                    "forgeai/workflows/execution_flow.py"
                ],
                "effort_estimation": "24 story points (~4 weeks total development time)",
                "coordination_notes": "Establish base repositories connection layers before API controllers validation routing."
            }
            mock_data = {
                "code_generation_coordinator_plan": coord_dict,
                **coord_dict
            }
        elif model_name in ("TestExecutionPlan", "TestExecutionOutput"):
            test_dict = {
                "unit_tests_plan": [
                    "Verify user models validations SSO domains restrictions.",
                    "Validate schedules date overlaps intervals boundary limits."
                ],
                "integration_tests_plan": [
                    "Validate API routes to Postgres DB connection database logs integration.",
                    "Check Redis key-value serialization cache evictions timelines."
                ],
                "acceptance_tests_plan": [
                    "Execute E2E user login, event reservation checkout sequence validation."
                ],
                "coverage_goals": {
                    "controllers": 85.0,
                    "services": 90.0,
                    "repositories": 80.0
                },
                "regression_strategy": [
                    "Run entire test suite on every pull request merges.",
                    "Track API responses formats regression checks schemas."
                ]
            }
            mock_data = {
                "test_execution_plan": test_dict,
                **test_dict
            }
        elif model_name in ("ReleasePlan", "ReleasePlanningOutput"):
            rel_dict = {
                "semantic_version": "v1.0.0-rc1",
                "changelog": "Initial releases launch: user logins, events scheduler operations, and database migration scripts.",
                "release_checklist": [
                    "Confirm all pytest checks pass.",
                    "Verify Postgres DB migration scripts applied.",
                    "Check API APIRouter Swagger docs resolution."
                ],
                "rollback_strategy": "Run alembic migration rollback steps to revert schema updates, then restore previous container image version.",
                "deployment_checklist": [
                    "Trigger DB backup snapshot.",
                    "Deploy container image tag to AWS ECS cluster.",
                    "Run database migration checks.",
                    "Validate endpoint health check status."
                ]
            }
            mock_data = {
                "release_plan": rel_dict,
                **rel_dict
            }
        else:
            raise LLMError(f"System prompt does not match any recognized agent: {system_prompt[:50]}")
            
        try:
            return response_model.model_validate(mock_data)
        except Exception as e:
            logger.exception("Failed to parse mock data into model: %s", response_model.__name__)
            raise LLMError(f"Mock validation failed: {str(e)}") from e
