        # Examen - package de déploiement

        Ce package contient :
        - `files/main.py` (API FastAPI retravaillée)
        - `files/requirements.txt`
        - `Dockerfile` (image recommandée pour construire l'API)
        - `my-secret-eval.yml`
        - `my-deployment-eval.yml`
        - `my-service-eval.yml`
        - `my-ingress-eval.yml`

        ## Étapes pas-à-pas (local -> cluster)

        1. **Construire l'image Docker FastAPI** (remplace `YOUR_DOCKERHUB_USER` par votre identifiant DockerHub)
           ```bash
           # placez-vous à la racine du dossier contenant ce Dockerfile
           docker build -t YOUR_DOCKERHUB_USER/fastapi-k8s:1.0.0 .
           docker login   # puis docker push
           docker push YOUR_DOCKERHUB_USER/fastapi-k8s:1.0.0
           ```
           > Si vous utilisez `minikube`, vous pouvez charger l'image directement :
> `minikube image load YOUR_DOCKERHUB_USER/fastapi-k8s:1.0.0`

        2. **(optionnel) adaptez `my-deployment-eval.yml`** si vous avez poussé l'image sous un autre nom. Recherchez la clé `image: datascientest/fastapi-k8s:1.0.0` et remplacez par votre image.

        3. **Appliquer le Secret puis les manifests** (dans l'ordre)
           ```bash
           kubectl apply -f my-secret-eval.yml
           kubectl apply -f my-deployment-eval.yml
           kubectl apply -f my-service-eval.yml
           kubectl apply -f my-ingress-eval.yml
           ```

        4. **Vérifier que les Pods sont démarrés**
           ```bash
           kubectl get pods -l app=datascientest-eval
           kubectl describe pod <pod-name>
           kubectl logs <pod-name> -c fastapi   # logs du conteneur FastAPI
           kubectl logs <pod-name> -c mysql     # logs du conteneur MySQL
           ```

        5. **Tester l'API localement (si vous n'avez pas d'Ingress configuré)**
           ```bash
           # Forwarder un port vers un des pods
           kubectl port-forward deployment/my-deployment-eval 8000:8000
           # puis dans un autre terminal
           curl http://127.0.0.1:8000/status
           curl http://127.0.0.1:8000/users
           ```

        6. **Si vous utilisez Ingress (DNS)**
           - Assurez-vous d'avoir un contrôleur Ingress (ex : nginx ingress controller).
           - Si vous utilisez `api.example.com` dans `my-ingress-eval.yml`, ajoutez une entrée DNS ou un /etc/hosts pointant vers l'IP du LoadBalancer (ou du node). Exemple pour tests locaux (minikube):
             ```bash
             # obtenir l'IP (exemple pour minikube)
             minikube ip
             # puis ajouter dans /etc/hosts :
             # <minikube-ip> api.example.com
             ```

        7. **Remarques importantes**
           - Chaque Pod contient sa propre instance MySQL (non répliquée). Ceci correspond à la consigne "chaque pod contient MySQL + FastAPI" ; en production on préférerait une seule base partagée ou une solution répliquée.
           - Le mot de passe `datascientest1234` est fourni via un Secret (`my-secret-eval.yml`). Ne le mettez pas en dur dans le code.
           - Si vous ne pouvez pas pousser l'image sur DockerHub, changez `my-deployment-eval.yml` pour pointer sur une image accessible par votre cluster (registry privée, image chargée dans minikube, etc.).

        Bonne chance — si tu veux, je peux :
        - adapter `my-deployment-eval.yml` pour minikube/kind,
        - générer un manifeste `kubectl apply -f all.yaml` qui concatène tout,
        - ou tester la validité YAML ici.
