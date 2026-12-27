import os
import pytz
from dotenv import load_dotenv

load_dotenv()

MADRID_TZ = pytz.timezone("Europe/Madrid")

TWITTER_USERNAME = os.getenv("TWITTER_USERNAME")
TWITTER_EMAIL = os.getenv("TWITTER_EMAIL")
TWITTER_PASSWORD = os.getenv("TWITTER_PASSWORD")

# Gemini API Keys Configuration (May 2026)
# Identity A: Pay-as-you-go Subscription (Primary Cloud) - High Performance
# Identity B: Gemini Pro Subscription (Family Shared) - Manual Opt-in Fallback
GEMINI_KEYS_METADATA = [
    {"key": os.getenv("GEMINI_API_KEY_1"), "type": "PAY-AS-YOU-GO", "label": "Identity A (Primary Cloud)"}
]

# Only include Identity B if explicitly enabled via environment
if os.getenv("ACTIVATE_BACKUP_KEY", "false").lower() == "true":
    GEMINI_KEYS_METADATA.append(
        {"key": os.getenv("GEMINI_API_KEY_2"), "type": "SUBSCRIPTION", "label": "Identity B (Family Shared)"}
    )

# Filter valid keys and keep metadata
GEMINI_API_KEYS_DATA = [k for k in GEMINI_KEYS_METADATA if k["key"]]
GEMINI_API_KEYS = [k["key"] for k in GEMINI_API_KEYS_DATA]

GEMINI_API_KEY = GEMINI_API_KEYS[0] if GEMINI_API_KEYS else None
if GEMINI_API_KEY and not os.getenv("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = GEMINI_API_KEY

GH_TOKEN = os.getenv("GH_TOKEN")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# Gemini Configuration (Dynamic Discovery Enabled)
GEMINI_API_VERSION = "v1beta"

TARGET_REPO = "nubenetes/awesome-kubernetes"

# Single Source of Truth for Database Location
INVENTORY_DIR = "data/inventory"
INVENTORY_PATH = "data/inventory.yaml"

NUBENETES_CATEGORIES = [
    'ChromeDevTools', 'GoogleCloudPlatform', 'about', 'agentic-ai-stack', 'ai-agents-mcp', 'ai-eng-app-frameworks', 'ai-eng-core-stack', 'ai-eng-infra-cloud', 'ai-eng-prod-evals', 'ai-engineering', 'ai-rag-okf', 'ai', 'angular', 
    'ansible', 'api', 'appointment-scheduling', 'argo', 'aws-architecture', 'aws-backup', 
    'aws-containers', 'aws-data', 'aws-databases', 'aws-devops', 'aws-iac', 'aws-messaging', 
    'aws-miscellaneous', 'aws-monitoring', 'aws-networking', 'aws-newfeatures', 'aws-pricing', 
    'aws-security', 'aws-serverless', 'aws-spain', 'aws-storage', 'aws-tools-scripts', 
    'aws-training', 'aws', 'azure', 'caching', 'chaos-engineering', 'chatgpt', 'cheatsheets', 
    'chef', 'cicd-kubernetes-plugins', 'cicd', 'cloud-arch-diagrams', 'cloud-asset-inventory', 
    'cloudflare', 'container-managers', 'crossplane', 'crunchydata', 'customer', 'databases', 'databricks', 
    'demos', 'devel-sites', 'developerportals', 'devops-tools', 'devops', 'devsecops', 
    'digital-money', 'digitalocean', 'docker', 'dom', 'dotnet', 'edge-computing', 'elearning', 
    'embedded-servlet-containers', 'enterprise-ai-platforms', 'eu-cloud-benelux',
    'eu-cloud-france', 'eu-cloud-germany', 'eu-cloud-iac-maturity', 'eu-cloud-italy',
    'eu-cloud-nordics', 'eu-cloud-resilience-sla', 'eu-cloud-spain',
    'eu-cloud-switzerland-dach', 'eu-cloud-uk', 'eu-cloud-workloads-stack',
    'eu-sovereign-cloud', 'faq', 'finops', 'flux', 'forward-deployed-engineering',
    'freelancing', 'git', 'gitops', 
    'golang', 'grafana', 'helm', 'hr', 'iac', 'ibm_cloud', 'index', 'interview-questions', 
    'introduction', 'istio', 'java-and-java-performance-optimization', 'java_app_servers', 
    'java_frameworks', 'javascript', 'jenkins-alternatives', 'jenkins', 
    'jvm-parameters-matrix-table', 'keptn', 'kubectl-commands', 'kubernetes-alternatives', 
    'kubernetes-autoscaling', 'kubernetes-backup-migrations', 'kubernetes-based-devel', 
    'kubernetes-bigdata', 'kubernetes-client-libraries', 'kubernetes-monitoring', 
    'kubernetes-networking', 'kubernetes-newsletters', 'kubernetes-on-premise', 
    'kubernetes-operators-controllers', 'kubernetes-releases', 'kubernetes-security', 
    'kubernetes-storage', 'kubernetes-tools', 'kubernetes-troubleshooting', 
    'kubernetes-tutorials', 'kubernetes', 'kustomize', 'lakehouse-data-platforms', 'linux-dev-env', 'linux', 
    'liquibase', 'lowcode-nocode', 'managed-kubernetes-in-public-cloud', 'matrix-table', 
    'maven-gradle', 'message-queue', 'mkdocs', 'mlops', 'monitoring',
    'neoclouds', 'neoclouds-apac', 'neoclouds-architecture-stack', 'neoclouds-europe',
    'neoclouds-iac-finops-sla', 'neoclouds-latam-africa', 'neoclouds-mena',
    'neoclouds-north-america', 'networking', 
    'newsfeeds', 'newsql', 'noops', 'nosql', 'nutanix', 'oauth', 'ocp3', 'ocp4', 'ocp5', 'openshift-pipelines', 
    'openshift', 'oraclecloud', 'other-awesome-lists', 'performance-testing-with-jenkins-and-jmeter', 
    'postman', 'private-cloud-solutions', 'project-management-methodology', 
    'project-management-tools', 'prometheus', 'public-cloud-solutions', 'pulumi', 'python', 
    'qa', 'rancher', 'react', 'recruitment', 'registries', 'remote-tech-jobs', 'scaffolding', 
    'scaleway', 'securityascode', 'serverless', 'servicemesh', 'snowflake', 'sonarqube', 'sre', 'stackstorm', 
    'swagger-code-generator-for-rest-apis', 'tekton', 'terraform', 'test-automation-frameworks', 
    'testops', 'uncategorized', 'visual-studio', 'vmware-exit-virtualization', 'web-servers', 'web3', 'workfromhome', 'xamarin', 'yaml'
]
