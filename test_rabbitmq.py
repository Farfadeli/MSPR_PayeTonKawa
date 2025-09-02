#!/usr/bin/env python3
"""
Script de test pour vérifier la connexion à RabbitMQ
"""
import pika
import json
import time
from datetime import datetime

def test_rabbitmq_connection():
    """Teste la connexion de base à RabbitMQ"""
    try:
        # Connexion à RabbitMQ (depuis l'extérieur du conteneur)
        connection = pika.BlockingConnection(
            pika.URLParameters('amqp://admin:password@localhost:5672')
        )
        channel = connection.channel()
        
        print("✅ Connexion à RabbitMQ réussie !")
        
        # Test de création d'exchange et queue
        channel.exchange_declare(exchange='test.exchange', exchange_type='topic')
        channel.queue_declare(queue='test.queue', durable=True)
        channel.queue_bind(exchange='test.exchange', queue='test.queue', routing_key='test.*')
        
        print("✅ Exchange et queue de test créés !")
        
        # Test d'envoi de message
        test_message = {
            "test": True,
            "timestamp": datetime.now().isoformat(),
            "message": "Test de connexion RabbitMQ"
        }
        
        channel.basic_publish(
            exchange='test.exchange',
            routing_key='test.message',
            body=json.dumps(test_message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        
        print("✅ Message de test envoyé !")
        
        # Test de réception de message
        def callback(ch, method, properties, body):
            message = json.loads(body.decode())
            print(f"✅ Message reçu : {message}")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            # Arrêter la consommation après le premier message
            ch.stop_consuming()
        
        channel.basic_consume(queue='test.queue', on_message_callback=callback)
        
        print("🔄 En attente de messages...")
        channel.start_consuming()
        
        # Nettoyage
        channel.queue_delete(queue='test.queue')
        channel.exchange_delete(exchange='test.exchange')
        connection.close()
        
        print("✅ Test RabbitMQ terminé avec succès !")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test RabbitMQ : {e}")
        return False

def test_rabbitmq_management_api():
    """Teste l'API de gestion RabbitMQ"""
    try:
        import requests
        from requests.auth import HTTPBasicAuth
        
        # Test de l'API de gestion
        response = requests.get(
            'http://localhost:15672/api/overview',
            auth=HTTPBasicAuth('admin', 'password'),
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API de gestion accessible !")
            print(f"   Version RabbitMQ : {data.get('rabbitmq_version', 'N/A')}")
            print(f"   Version Erlang : {data.get('erlang_version', 'N/A')}")
            return True
        else:
            print(f"❌ Erreur API de gestion : {response.status_code}")
            return False
            
    except ImportError:
        print("⚠️  Module 'requests' non disponible pour tester l'API de gestion")
        return True  # Ce n'est pas critique
    except Exception as e:
        print(f"❌ Erreur lors du test de l'API de gestion : {e}")
        return False

if __name__ == "__main__":
    print("🐰 Test de la configuration RabbitMQ")
    print("=" * 50)
    
    # Test de l'API de gestion
    print("\n1. Test de l'API de gestion...")
    test_rabbitmq_management_api()
    
    # Test de la connexion AMQP
    print("\n2. Test de la connexion AMQP...")
    test_rabbitmq_connection()
    
    print("\n🎉 Tests terminés !")
    print("\nPour accéder à l'interface web : http://localhost:15672")
    print("Credentials : admin / password")
