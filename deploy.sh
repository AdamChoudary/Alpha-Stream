#!/bin/bash
set -e

echo "======================================"
echo "🚀 Building AlphaStream Docker Images"
echo "======================================"

# Evaluate minikube docker-env if running inside minikube
# eval $(minikube docker-env)

for dir in services/producers/* services/consumers/*; do
  svc=$(basename $dir)
  echo "-> Building Native Messaging Proxy: $svc"
  docker build -t alphastream-$svc:latest -f "$dir/Dockerfile" .
done

echo "======================================"
echo "☸️ Applying Kubernetes Manifests"
echo "======================================"

kubectl apply -f k8s/infrastructure/
kubectl apply -f k8s/applications/native-kafka-mesh.yaml

echo "======================================"
echo "✅ Native Kafka Deployment Complete!"
echo "Run 'kubectl get pods' to view your 8 distributed streaming proxies."
echo "======================================"
