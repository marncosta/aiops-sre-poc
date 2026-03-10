all: kafka prometheus processor grafana
.PHONY: all kafka prometheus processor grafana clean

kafka:
  kubectl apply -f k8s/kafka.yaml

prometheus:
  helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
  helm install prometheus prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace

processor:
  kubectl apply -f k8s/aiops-processor.yaml

grafana:
  kubectl port-forward svc/prometheus-grafana 3000:80 -n monitoring

clean:
  helm uninstall prometheus -n monitoring
  kubectl delete -f k8s/
  minikube delete
