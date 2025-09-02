# 🐰 Guide RabbitMQ - Paye Ton Kawa

## 🔧 Configuration actuelle

Votre RabbitMQ est déjà configuré et fonctionnel !

### Informations de connexion
- **Interface Web** : http://localhost:15672
- **Utilisateur** : `admin`
- **Mot de passe** : `password`
- **URL AMQP** : `amqp://admin:password@rabbitmq:5672` (depuis les conteneurs)
- **URL AMQP externe** : `amqp://admin:password@localhost:5672`

### Conteneur Docker
- **Nom** : `rabbitmq_broker`
- **Image** : `rabbitmq:3.12-management`
- **Ports** : 5672 (AMQP), 15672 (Web UI)

---

## 🎯 Concepts de base RabbitMQ

### Exchanges (Échangeurs)
- **Direct** : Routage exact par clé
- **Topic** : Routage par motifs (wildcards)
- **Fanout** : Diffusion à toutes les queues liées
- **Headers** : Routage par headers

### Queues (Files d'attente)
- Stockent les messages
- Peuvent être durables (persistent après redémarrage)
- Peuvent avoir des TTL, priorités, etc.

### Routing Keys
- Chaînes utilisées pour router les messages
- Exemples : `client.created`, `order.shipped`, `payment.failed`

---

## 🚀 Utilisation dans vos APIs

### 1. Structure des événements

Vos événements suivent cette structure :
```json
{
  "data": {
    "event_type": "client_created",
    "client_id": "123",
    "client_email": "user@example.com"
  },
  "sender": "clients",
  "timestamp": "1672531200.123"
}
```

### 2. Publication d'événements

Dans vos routes FastAPI :
```python
from events.client_events import publish_client_created

@router.post("/clients")
async def create_client(client_data):
    # ... logique de création ...
    
    # Publier l'événement
    await publish_client_created(client_data)
```

### 3. Consommation d'événements

Les consumers démarrent automatiquement avec l'application :
```python
def handle_order_events(message):
    event_type = message.get("data", {}).get("event_type")
    if event_type == "order_created":
        # Traiter la nouvelle commande
        pass
```

---

## 📋 Exchanges et Queues recommandés

### Pour le service Clients
- **Exchange** : `clients.events` (type: topic)
- **Routing Keys** :
  - `client.created`
  - `client.updated` 
  - `client.deleted`

### Pour le service Commands
- **Exchange** : `commands.events` (type: topic)
- **Routing Keys** :
  - `order.created`
  - `order.updated`
  - `order.cancelled`
  - `order.shipped`

### Pour le service Products
- **Exchange** : `products.events` (type: topic)
- **Routing Keys** :
  - `product.created`
  - `product.updated`
  - `product.deleted`
  - `product.stock_low`

---

## 🔧 Commandes utiles

### Vérifier le statut du conteneur
```powershell
docker ps --filter "name=rabbitmq_broker"
```

### Voir les logs RabbitMQ
```powershell
docker logs rabbitmq_broker --tail 50
```

### Redémarrer RabbitMQ
```powershell
docker restart rabbitmq_broker
```

### Accéder au shell RabbitMQ
```powershell
docker exec -it rabbitmq_broker bash
```

### Commandes RabbitMQ dans le conteneur
```bash
# Lister les queues
rabbitmqctl list_queues

# Lister les exchanges
rabbitmqctl list_exchanges

# Lister les bindings
rabbitmqctl list_bindings

# Statut du serveur
rabbitmqctl status
```

---

## 🔍 Interface Web RabbitMQ

Accédez à http://localhost:15672 avec admin/password pour :

### Onglets principaux
- **Overview** : Vue d'ensemble du serveur
- **Connections** : Connexions actives
- **Channels** : Canaux de communication
- **Exchanges** : Gestion des exchanges
- **Queues** : Gestion des queues et messages
- **Admin** : Gestion des utilisateurs et permissions

### Fonctionnalités utiles
- **Publish Message** : Tester l'envoi de messages
- **Get Messages** : Récupérer des messages d'une queue
- **Purge Queue** : Vider une queue
- **Delete Queue/Exchange** : Supprimer des ressources

---

## 🛠 Patterns d'utilisation courants

### 1. Communication entre microservices
```python
# Service A publie un événement
await publish_event_async(
    exchange="orders.events",
    routing_key="order.created",
    message={"order_id": 123, "client_id": 456}
)

# Service B écoute et traite l'événement
def handle_order_created(message):
    order_id = message["data"]["order_id"]
    # Traiter la nouvelle commande
```

### 2. Notifications en temps réel
```python
# Publier une notification
await publish_event_async(
    exchange="notifications.events",
    routing_key="notification.email",
    message={
        "recipient": "user@example.com",
        "subject": "Votre commande est prête",
        "template": "order_ready"
    }
)
```

### 3. Audit et logging
```python
# Publier un événement d'audit
await publish_event_async(
    exchange="audit.events",
    routing_key="audit.user_action",
    message={
        "user_id": 123,
        "action": "client_created",
        "resource_id": "client_456"
    }
)
```

---

## 🚨 Bonnes pratiques

### Gestion des erreurs
- Toujours gérer les exceptions lors de la publication
- Utiliser des DLX (Dead Letter Exchanges) pour les messages en erreur
- Implémenter un retry avec backoff exponentiel

### Performance
- Réutiliser les connexions
- Utiliser des pools de connexions pour les fortes charges
- Déclarer les exchanges/queues au démarrage

### Sécurité
- Utiliser des utilisateurs dédiés avec permissions limitées
- Chiffrer les connexions en production (TLS)
- Valider tous les messages entrants

### Monitoring
- Surveiller les queues qui grossissent
- Alerter sur les connexions fermées
- Monitorer la mémoire et le disque

---

## 🔄 Redémarrage des services

Après avoir modifié la configuration, redémarrez vos conteneurs :

```powershell
# Reconstruire et redémarrer
docker-compose down
docker-compose up --build -d

# Ou juste redémarrer un service
docker-compose restart clients-api
```

---

## 🆘 Dépannage

### Problèmes de connexion
1. Vérifier que le conteneur RabbitMQ fonctionne
2. Vérifier les ports exposés
3. Vérifier les credentials
4. Examiner les logs du conteneur

### Messages non traités
1. Vérifier les bindings entre exchanges et queues
2. Vérifier les routing keys
3. Examiner les DLX si configurées
4. Vérifier les ACK des messages

### Performance lente
1. Monitorer l'utilisation mémoire
2. Vérifier la persistance des messages
3. Ajuster les prefetch counts
4. Optimiser les consumers
