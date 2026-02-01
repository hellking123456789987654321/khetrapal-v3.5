# Deployment Guide - Super SOC Platform

## Overview

This guide provides step-by-step instructions for deploying the Super SOC Platform to production environments.

## Prerequisites

### Hardware Requirements

**Minimum (Development/Testing)**
- 4 CPU cores
- 16 GB RAM
- 100 GB SSD storage
- 1 Gbps network

**Recommended (Production - Small)**
- 16 CPU cores
- 64 GB RAM
- 1 TB SSD storage (OS + Apps)
- 10 TB HDD storage (Data)
- 10 Gbps network

**Enterprise (Production - Large)**
- 64+ CPU cores (distributed across nodes)
- 256+ GB RAM
- Multi-node Kubernetes cluster
- High-performance storage (NVMe SSD)
- Redundant 10+ Gbps network

### Software Requirements

- **OS**: Ubuntu 22.04 LTS, RHEL 8/9, or compatible Linux distribution
- **Docker**: 20.10+
- **Kubernetes**: 1.24+
- **Helm**: 3.8+
- **kubectl**: Matching Kubernetes version
- **Python**: 3.11+
- **Go**: 1.21+ (for building agents)
- **Node.js**: 18+ (for dashboard)

## Deployment Options

### 1. Docker Compose (Development/Testing)

Quick start for development and testing.

```bash
# Clone repository
git clone <repository-url>
cd super-soc

# Create environment file
cp .env.example .env
# Edit .env with your configuration

# Start infrastructure services
docker-compose -f deploy/docker/docker-compose.infrastructure.yml up -d

# Wait for services to be ready
sleep 30

# Run database migrations
docker-compose -f deploy/docker/docker-compose.yml run --rm migrate

# Start all services
docker-compose -f deploy/docker/docker-compose.yml up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Kubernetes (Production)

Production deployment using Kubernetes and Helm.

#### 2.1 Cluster Setup

**Option A: Managed Kubernetes (Recommended)**

- AWS EKS
- Azure AKS
- Google GKE
- DigitalOcean Kubernetes

```bash
# AWS EKS example
eksctl create cluster \
  --name supersoc-prod \
  --version 1.28 \
  --region us-west-2 \
  --nodegroup-name standard-workers \
  --node-type m5.2xlarge \
  --nodes 3 \
  --nodes-min 3 \
  --nodes-max 10 \
  --managed
```

**Option B: Self-Managed Kubernetes**

Use kubeadm, kops, or Rancher to set up cluster.

#### 2.2 Install Required Components

**Cert Manager (for TLS)**

```bash
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml
```

**Ingress Controller**

```bash
# NGINX Ingress Controller
helm upgrade --install ingress-nginx ingress-nginx \
  --repo https://kubernetes.github.io/ingress-nginx \
  --namespace ingress-nginx --create-namespace
```

**Storage Class**

Ensure you have a default storage class configured:

```bash
kubectl get storageclass
```

#### 2.3 Create Namespace

```bash
kubectl create namespace security
kubectl label namespace security istio-injection=enabled
```

#### 2.4 Configure Secrets

```bash
# Create secrets
kubectl create secret generic supersoc-secrets \
  --namespace security \
  --from-literal=postgres-password=<secure-password> \
  --from-literal=redis-password=<secure-password> \
  --from-literal=secret-key=<secure-key> \
  --from-literal=openai-api-key=<your-key> \
  --from-literal=anthropic-api-key=<your-key>

# Create TLS secret
kubectl create secret tls supersoc-tls \
  --namespace security \
  --cert=path/to/tls.crt \
  --key=path/to/tls.key
```

#### 2.5 Deploy with Helm

```bash
# Add Helm repository (if hosted)
helm repo add supersoc https://charts.supersoc.io
helm repo update

# Install from local charts
helm install supersoc ./deploy/helm/supersoc \
  --namespace security \
  --values ./deploy/helm/values-prod.yaml \
  --wait \
  --timeout 10m

# Verify installation
helm list -n security
kubectl get pods -n security
```

#### 2.6 Configure Ingress

```yaml
# ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: supersoc-ingress
  namespace: security
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - soc.yourdomain.com
    secretName: supersoc-tls
  rules:
  - host: soc.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: supersoc-gateway
            port:
              number: 8000
```

```bash
kubectl apply -f ingress.yaml
```

### 3. Production Checklist

#### Pre-Deployment

- [ ] Infrastructure provisioned and configured
- [ ] DNS records configured
- [ ] TLS certificates obtained
- [ ] Secrets generated and stored securely
- [ ] Backup strategy defined
- [ ] Monitoring and alerting configured
- [ ] Log aggregation configured
- [ ] Disaster recovery plan documented

#### Security

- [ ] Change all default passwords
- [ ] Configure firewall rules
- [ ] Enable network policies
- [ ] Configure RBAC
- [ ] Enable audit logging
- [ ] Configure mTLS for service mesh
- [ ] Set up secrets management (Vault)
- [ ] Configure security scanning
- [ ] Implement rate limiting
- [ ] Configure DDoS protection

#### Database

- [ ] Configure PostgreSQL replication
- [ ] Configure automated backups
- [ ] Set up connection pooling
- [ ] Configure appropriate indexes
- [ ] Set retention policies
- [ ] Test restore procedures

#### Performance

- [ ] Configure autoscaling policies
- [ ] Set resource limits and requests
- [ ] Configure caching
- [ ] Enable compression
- [ ] Configure CDN for static assets
- [ ] Optimize database queries
- [ ] Set up performance monitoring

#### Monitoring

- [ ] Deploy Prometheus and Grafana
- [ ] Configure service monitors
- [ ] Set up alerting rules
- [ ] Configure log aggregation
- [ ] Enable distributed tracing
- [ ] Create dashboards
- [ ] Test alert delivery

### 4. Configuration

#### Environment Variables

Edit `.env` or create ConfigMap/Secret in Kubernetes:

```bash
# API Configuration
SERVICE_NAME=supersoc-gateway
ENVIRONMENT=production
API_HOST=0.0.0.0
API_PORT=8000

# Database - PostgreSQL
POSTGRES_HOST=postgres.security.svc.cluster.local
POSTGRES_PORT=5432
POSTGRES_DB=supersoc
POSTGRES_USER=supersoc
POSTGRES_PASSWORD=<from-secret>

# Database - ClickHouse
CLICKHOUSE_HOST=clickhouse.security.svc.cluster.local
CLICKHOUSE_PORT=9000

# Redis
REDIS_HOST=redis.security.svc.cluster.local
REDIS_PORT=6379
REDIS_PASSWORD=<from-secret>

# Kafka
KAFKA_BROKERS=kafka-0.kafka-headless.security.svc.cluster.local:9092,kafka-1.kafka-headless.security.svc.cluster.local:9092

# OpenSearch
OPENSEARCH_HOST=opensearch.security.svc.cluster.local
OPENSEARCH_PORT=9200

# Security
SECRET_KEY=<from-secret>
JWT_PRIVATE_KEY_PATH=/secrets/jwt-private.pem
JWT_PUBLIC_KEY_PATH=/secrets/jwt-public.pem

# AI/ML
OPENAI_API_KEY=<from-secret>
ANTHROPIC_API_KEY=<from-secret>

# Feature Flags
AUTONOMOUS_MODE_ENABLED=false
AUTO_RESPONSE_ENABLED=false
HUMAN_APPROVAL_REQUIRED=true

# Observability
TRACING_ENABLED=true
TRACING_ENDPOINT=http://jaeger-collector.monitoring.svc.cluster.local:14268/api/traces
METRICS_ENABLED=true
```

### 5. Post-Deployment

#### Verify Deployment

```bash
# Check pod status
kubectl get pods -n security

# Check services
kubectl get svc -n security

# Check ingress
kubectl get ingress -n security

# View logs
kubectl logs -f deployment/supersoc-gateway -n security

# Test API
curl https://soc.yourdomain.com/health
```

#### Create Initial Admin User

```bash
# Port forward to gateway
kubectl port-forward -n security svc/supersoc-gateway 8000:8000

# Create admin user
python scripts/create_admin_user.py \
  --username admin \
  --email admin@yourdomain.com \
  --password <secure-password>
```

#### Configure Data Retention

```bash
# Update retention policies
kubectl exec -it -n security deployment/supersoc-siem -- \
  python scripts/set_retention_policy.py \
  --hot-days 30 \
  --warm-days 90 \
  --cold-days 2555  # 7 years
```

### 6. Backup and Recovery

#### Backup Strategy

**Daily Backups**
```bash
# PostgreSQL backup
pg_dump -h $POSTGRES_HOST -U $POSTGRES_USER $POSTGRES_DB | \
  gzip > supersoc-backup-$(date +%Y%m%d).sql.gz

# Upload to S3/object storage
aws s3 cp supersoc-backup-$(date +%Y%m%d).sql.gz \
  s3://supersoc-backups/daily/
```

**Continuous Backups**
- Enable PostgreSQL WAL archiving
- Enable ClickHouse backups to S3
- Configure Redis persistence (RDB + AOF)

#### Restore Procedure

```bash
# Restore PostgreSQL
gunzip < supersoc-backup-20260110.sql.gz | \
  psql -h $POSTGRES_HOST -U $POSTGRES_USER $POSTGRES_DB

# Restart services
kubectl rollout restart deployment -n security
```

### 7. Scaling

#### Horizontal Scaling

```bash
# Scale gateway
kubectl scale deployment supersoc-gateway --replicas=5 -n security

# Scale SIEM service
kubectl scale deployment supersoc-siem --replicas=3 -n security

# Scale AI service
kubectl scale deployment supersoc-ai --replicas=2 -n security
```

#### Autoscaling

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: supersoc-gateway
  namespace: security
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: supersoc-gateway
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### 8. Monitoring and Observability

#### Access Dashboards

```bash
# Grafana
kubectl port-forward -n monitoring svc/grafana 3000:3000
# Access at http://localhost:3000

# Prometheus
kubectl port-forward -n monitoring svc/prometheus 9090:9090
# Access at http://localhost:9090

# Jaeger
kubectl port-forward -n monitoring svc/jaeger-query 16686:16686
# Access at http://localhost:16686

# Kibana (for OpenSearch)
kubectl port-forward -n security svc/opensearch-dashboards 5601:5601
# Access at http://localhost:5601
```

### 9. Troubleshooting

#### Common Issues

**Pods not starting**
```bash
# Check events
kubectl describe pod <pod-name> -n security

# Check logs
kubectl logs <pod-name> -n security

# Check resource constraints
kubectl top pods -n security
```

**Database connection issues**
```bash
# Test connectivity
kubectl run -it --rm debug --image=postgres:15 --restart=Never -- \
  psql -h postgres.security.svc.cluster.local -U supersoc

# Check service endpoints
kubectl get endpoints -n security
```

**Performance issues**
```bash
# Check resource usage
kubectl top nodes
kubectl top pods -n security

# Check for throttling
kubectl describe node <node-name>

# Check slow queries
# Access PostgreSQL and run:
SELECT query, calls, total_time, mean_time 
FROM pg_stat_statements 
ORDER BY total_time DESC 
LIMIT 10;
```

### 10. Maintenance

#### Rolling Updates

```bash
# Update image
helm upgrade supersoc ./deploy/helm/supersoc \
  --namespace security \
  --set image.tag=v1.1.0 \
  --reuse-values

# Check rollout status
kubectl rollout status deployment/supersoc-gateway -n security

# Rollback if needed
kubectl rollout undo deployment/supersoc-gateway -n security
```

#### Database Migrations

```bash
# Run migrations
kubectl exec -it deployment/supersoc-gateway -n security -- \
  python scripts/migrate.py up

# Check migration status
kubectl exec -it deployment/supersoc-gateway -n security -- \
  python scripts/migrate.py status
```

### 11. Security Hardening

#### Network Policies

```yaml
# Example network policy
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: supersoc-gateway-policy
  namespace: security
spec:
  podSelector:
    matchLabels:
      app: supersoc-gateway
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
    ports:
    - protocol: TCP
      port: 8000
  egress:
  - to:
    - podSelector:
        matchLabels:
          app: postgres
    ports:
    - protocol: TCP
      port: 5432
```

#### Pod Security

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: supersoc-gateway
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    fsGroup: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
  - name: gateway
    image: supersoc/gateway:latest
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      capabilities:
        drop:
        - ALL
```

### 12. Disaster Recovery

#### Disaster Recovery Plan

1. **Data Loss Scenario**
   - Restore from latest backup
   - Replay WAL logs if available
   - Validate data integrity
   - Resume operations

2. **Complete Cluster Failure**
   - Provision new cluster
   - Restore infrastructure from IaC
   - Restore application from Helm charts
   - Restore data from backups
   - Update DNS
   - Validate operations

3. **Regional Outage**
   - Failover to backup region
   - Update DNS to backup region
   - Monitor replication lag
   - Failback when primary region recovers

### 13. Compliance

#### Audit Configuration

```bash
# Enable Kubernetes audit logging
# Add to kube-apiserver flags:
--audit-policy-file=/etc/kubernetes/audit-policy.yaml
--audit-log-path=/var/log/kubernetes/audit.log
--audit-log-maxage=30
--audit-log-maxbackup=10
--audit-log-maxsize=100
```

#### Compliance Reports

```bash
# Generate SOC 2 compliance report
kubectl exec -it deployment/supersoc-gateway -n security -- \
  python scripts/generate_compliance_report.py --framework soc2

# Generate GDPR compliance report
kubectl exec -it deployment/supersoc-gateway -n security -- \
  python scripts/generate_compliance_report.py --framework gdpr
```

## Support

For deployment support:
- Documentation: https://docs.supersoc.io
- Email: support@supersoc.example.com
- Community: https://community.supersoc.io
