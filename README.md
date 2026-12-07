# spring-jvm-vs-native

Démo comparative **Spring Boot (JVM)** vs **GraalVM Native Image** avec monitoring temps réel (**cAdvisor**, **Prometheus**, **Grafana**, **Spring Boot Actuator**, **Micrometer**) et base **PostgreSQL**.

## Architecture

| Service | Rôle | Port hôte | Image / Build |
| :--- | :--- | :--- | :--- |
| `application-jvm` | API Spring Boot sur JVM (Java 25) | `8080` | `./spring-jvm/Dockerfile` |
| `application-native` | API Spring Boot compilée en binaire natif (GraalVM 25) | `8081` | `./spring-native/Dockerfile` |
| `postgres` | Base de données PostgreSQL | `5432` | `postgres:17-alpine` |
| `flyway` | Migrations SQL one-shot (`flyway/sql`) | — | `flyway/flyway:11-alpine` |
| `cadvisor` | Métriques mémoire/CPU des conteneurs | `8088` | `ghcr.io/google/cadvisor:v0.55.1` |
| `prometheus` | Collecte des métriques (toutes les 2s) | `9090` | `prom/prometheus:v3.2.1` |
| `grafana` | Dashboard temps réel (refresh 2s) | `3000` | `grafana/grafana:12.0.1` |
| `load-generator` | Générateur de charge HTTP (profil `load`) | — | `./load-generator/Dockerfile` |

## Scénario de démonstration (Midi-Conf)

### 1. Démarrer la stack applicative et de monitoring

```bash
docker compose up -d --build
```

*(Note : la compilation GraalVM Native Image nécessite idéalement 4 à 8 Go de RAM alloués à Docker Desktop.)*

### 2. Ouvrir Grafana

Accéder à **`http://localhost:3000`** : le dashboard **« Spring Boot: JVM vs GraalVM Native Image »** s'ouvre automatiquement en page d'accueil (accès anonyme activé, sinon `admin` / `admin`).

Le dashboard est également importable manuellement via [`monitoring/grafana/dashboards/jvm-vs-native-dashboard.json`](monitoring/grafana/dashboards/jvm-vs-native-dashboard.json).

Avant de lancer la charge, observer les métriques **à vide** : temps de démarrage dans les logs (`docker compose logs application-jvm application-native`) et empreinte mémoire initiale.

### 3. Déclencher le scénario de création de commandes e-commerce

```bash
docker compose --profile load run --rm load-generator
```

Ce service envoie simultanément des requêtes `POST /api/orders` sur `application-jvm` et `application-native` pendant 60 secondes (10 threads concurrents par cible). Il est possible de personnaliser la charge :

```bash
docker compose --profile load run --rm -e DURATION_SECONDS=120 -e CONCURRENCY=20 load-generator
```

### 4. Observer et comparer en direct

Sur Grafana (`now-5m`, refresh `2s`), observer :
- La **mémoire RSS par processus** (`container_memory_rss`) en MiB et le gain mémoire %
- Le **CPU**, le **débit HTTP** et la **latence moyenne**.

### 5. Arrêter la démo

```bash
docker compose down -v
```
