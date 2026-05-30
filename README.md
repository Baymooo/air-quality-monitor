# Air Quality Monitor — Kubernetes Project
## IFB-452 Komputasi Awan | Evaluasi 3

Aplikasi pemantauan kualitas udara berbasis Flask yang di-deploy di Amazon EKS.
Tema: **SDG 11 — Kota dan Pemukiman Berkelanjutan**

---

## Struktur Project

```
air-quality-monitor/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── Dockerfile             # Container image
├── templates/
│   └── index.html         # Frontend UI
└── k8s/
    ├── configmap.yaml     # Environment variables
    ├── deployment.yaml    # Pod deployment
    ├── service.yaml       # ClusterIP service
    ├── ingress.yaml       # Nginx ingress
    └── hpa.yaml           # Horizontal Pod Autoscaler
```

---

## Langkah Deploy

### 1. Build & Push Docker Image

```bash
# Build image
docker build -t air-quality-monitor:v1 .

# Login Docker Hub
docker login

# Tag image (ganti <username> dengan Docker Hub kamu)
docker tag air-quality-monitor:v1 <username>/air-quality-monitor:v1

# Push ke Docker Hub
docker push <username>/air-quality-monitor:v1
```

> **Setelah push**, edit `k8s/deployment.yaml` baris `image:` — ganti `USERNAME_DOCKERHUB` dengan username kamu.

---

### 2. Buat Cluster Amazon EKS

```bash
eksctl create cluster \
  --name sdg-cluster \
  --region us-east-1 \
  --nodes 2 \
  --node-type t3.small
```

Verifikasi node aktif:
```bash
kubectl get nodes
```

---

### 3. Install Ingress Controller (Nginx)

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.11.3/deploy/static/provider/aws/deploy.yaml
```

Tunggu hingga controller running:
```bash
kubectl get pods -n ingress-nginx
```

---

### 4. Apply Semua Manifest

```bash
kubectl apply -f k8s/
```

Verifikasi:
```bash
kubectl get pods
kubectl get svc
kubectl get ingress
kubectl get hpa
```

---

### 5. Akses Aplikasi

```bash
kubectl get ingress
# Salin ADDRESS, buka di browser http://<ADDRESS>
```

---

### 6. Uji Load Balancing

```bash
kubectl logs -f -l app=air-quality --prefix
# Perhatikan nama pod yang berbeda di setiap request
```

---

### 7. Uji Auto Scaling (HPA)

```bash
# Jalankan load generator
kubectl run load-generator \
  --image=busybox \
  --restart=Never \
  -- /bin/sh -c 'for i in $(seq 40); do (while true; do wget -q -O- http://air-quality-service/ >/dev/null 2>&1; done) & done; wait'

# Monitor HPA di terminal lain
kubectl get hpa -w
```

Hentikan load test:
```bash
kubectl delete pod load-generator
```

---

### 8. Uji Self Healing

```bash
# Hapus salah satu pod
kubectl delete pod <nama-pod>

# Cek pod baru terbentuk otomatis
kubectl get pods
```
