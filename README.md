# FinOps Management Library

Une bibliothèque Python complète pour gérer les opérations FinOps (Financial Operations) dans un environnement cloud multi-fournisseurs.

## Fonctionnalités

### 1. Gestion des Ressources (Resource Manager)
- **CRUD complet** : Créer, lire, mettre à jour, supprimer des ressources cloud
- **Filtrage avancé** : Par fournisseur cloud, type de ressource, région
- **Suivi des coûts** : Enregistrement et historique des dépenses par ressource
- **Métriques d'utilisation** : Collecte des métriques de performance

```python
from finops import ResourceManager
from finops.models import CloudProvider, ResourceType

resource_mgr = ResourceManager()

# Créer une ressource
resource = resource_mgr.create_resource(
    id="aws-instance-1",
    name="Web Server",
    resource_type=ResourceType.COMPUTE,
    provider=CloudProvider.AWS,
    region="us-east-1",
    tags={"env": "production"}
)

# Lister les ressources
aws_resources = resource_mgr.list_resources(provider=CloudProvider.AWS)
```

### 2. Gestion des Budgets (Budget Manager)
- **Création et suivi** des budgets mensuels
- **Alertes de seuil** : Notifications quand le seuil d'alerte est atteint
- **Prévisions de dépenses** : Calcul des dépenses projetées basé sur les tendances
- **Historique des dépenses** : Suivi des dépenses par catégorie

```python
from finops import BudgetManager

budget_mgr = BudgetManager()

# Créer un budget
budget = budget_mgr.create_budget(
    id="budget-prod",
    name="Production Environment",
    monthly_limit=10000,
    alert_threshold=0.8
)

# Enregistrer une dépense
budget_mgr.record_spending(
    "budget-prod",
    {"amount": 500, "resource_id": "aws-instance-1"}
)

# Obtenir le statut du budget
status = budget_mgr.get_budget_status("budget-prod")
```

### 3. Système de Monitoring (Monitoring System)
- **Collecte de métriques** : CPU, mémoire, stockage, latence, etc.
- **Détection d'anomalies** : Identification des écarts par rapport aux valeurs attendues
- **Baselines** : Configuration de valeurs de référence pour chaque ressource
- **État de santé** : Évaluation de la santé des ressources

```python
from finops import MonitoringSystem

monitoring = MonitoringSystem()

# Enregistrer une métrique
monitoring.record_metric("res-1", "cpu_usage", 75.5, "percent")

# Définir une baseline
monitoring.set_baseline("res-1", "cpu_usage", 60)

# Détecter les anomalies
anomaly = monitoring.detect_anomalies("res-1", "cpu_usage")

# Obtenir l'état de santé
health = monitoring.get_health_status("res-1")
```

### 4. Système d'Alertes (Alert System)
- **Création d'alertes** avec niveaux de sévérité (info, warning, critical)
- **Règles d'alerte** : Déclenchement automatique basé sur des conditions
- **Handlers d'alertes** : Intégration avec des systèmes externes
- **Gestion des alertes** : Accusé de réception et suppression

```python
from finops import AlertSystem
from finops.models import AlertSeverity

alerts = AlertSystem()

# Créer une alerte directe
alert = alerts.create_alert(
    title="Budget Exceeded",
    message="Production budget has exceeded threshold",
    severity=AlertSeverity.CRITICAL
)

# Créer une règle d'alerte
def high_cost_rule(context):
    return context.get("daily_cost", 0) > 500

alerts.create_rule(
    name="High Daily Cost",
    condition=high_cost_rule,
    alert_config={
        "title": "High Daily Cost",
        "severity": AlertSeverity.WARNING
    }
)
```

### 5. Moteur d'Optimisation (Optimization Engine)
- **Ressources inactives** : Identification des ressources peu utilisées
- **Surprovisionnement** : Recommandations de réduction de taille
- **Reserved Instances** : Suggestions d'achat d'instances réservées
- **Optimisation du stockage** : Recommandations de migration vers un stockage moins cher

```python
from finops import OptimizationEngine

optimizer = OptimizationEngine()

# Créer une recommandation
rec = optimizer.create_recommendation(
    resource_id="res-1",
    title="Downsize Resource",
    description="Resource is oversized",
    estimated_savings=100.0,
    priority="high"
)

# Obtenir les recommandations
recommendations = optimizer.get_recommendations()

# Obtenir les économies totales
total_savings = optimizer.get_total_savings()
```

### 6. Générateur de Rapports (Report Generator)
- **Rapports de coûts** : Analyse des dépenses par budget
- **Rapports de ressources** : Inventaire des ressources deployées
- **Rapports de monitoring** : État de santé et métriques
- **Rapports d'alertes** : Incidents et notifications
- **Rapports d'optimisation** : Recommandations et économies potentielles
- **Résumé exécutif** : Vue d'ensemble complète
- **Export** : JSON, CSV

```python
from finops import ReportGenerator

reporter = ReportGenerator()

# Générer un résumé exécutif
report = reporter.generate_executive_summary(
    budget_mgr, resource_mgr, monitoring, alerts, optimizer
)

# Exporter en JSON
filename = reporter.export_to_json(report)

# Exporter en CSV
filename = reporter.export_to_csv(report)
```

## Installation

```bash
# Cloner le repository
git clone <repository-url>
cd FinOps-SandBox

# Aucune dépendance externe requise - utilise uniquement la stdlib Python
```

## Utilisation Rapide

Voir le fichier `examples.py` pour un exemple complet montrant toutes les fonctionnalités.

```bash
python examples.py
```

## Tests

Exécuter la suite de tests unitaires :

```bash
python -m pytest test_finops.py -v
# ou
python -m unittest test_finops.py
```

## Structure du Projet

```
FinOps-SandBox/
├── finops/
│   ├── __init__.py              # Point d'entrée principal
│   ├── models.py                # Modèles de données
│   ├── resource_manager.py      # Gestion des ressources
│   ├── budget_manager.py        # Gestion des budgets
│   ├── monitoring.py            # Système de monitoring
│   ├── alerts.py                # Système d'alertes
│   ├── optimization.py          # Moteur d'optimisation
│   └── reporting.py             # Générateur de rapports
├── examples.py                  # Exemple d'utilisation complet
├── test_finops.py              # Tests unitaires
└── README.md                    # Cette documentation
```

## Architecture

La bibliothèque est organisée en modules indépendants permettant une utilisation flexible :

```
┌─────────────────────────────────────────────┐
│          ReportGenerator                     │
│        (Rapports & Exports)                  │
└─────────────────────────────────────────────┘
         ↑         ↑         ↑         ↑
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Budget      │ │ Monitoring   │ │ Optimization │ │ Alert        │
│  Manager     │ │ System       │ │ Engine       │ │ System       │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
         ↑              ↑                ↑              ↑
└─────────────────────────────────────────────────────────────────────┘
│          ResourceManager (Core)                                     │
│        (Gestion des ressources)                                     │
└─────────────────────────────────────────────────────────────────────┘
         ↑              ↑                ↑              ↑
┌─────────────────────────────────────────────────────────────────────┐
│          Models (Data Structures)                                    │
│  ├ CloudResource                                                    │
│  ├ CostData                                                         │
│  ├ UsageMetric                                                      │
│  ├ Budget                                                           │
│  ├ Alert                                                            │
│  └ Recommendation                                                   │
└─────────────────────────────────────────────────────────────────────┘
```

## Cas d'Usage

### 1. Suivi des Budgets Multi-Cloud
Gérer et suivre les budgets à travers AWS, Azure et GCP pour une visibilité complète des dépenses.

### 2. Détection des Anomalies
Identifier automatiquement les ressources avec une consommation anormale (CPU, mémoire, coûts).

### 3. Recommandations d'Optimisation
Obtenir des recommandations pour réduire les coûts (terminate idle resources, downsize, acheter des RIs).

### 4. Alertes et Notifications
Configurer des alertes personnalisées pour les seuils de budget, anomalies et conditions d'exploitation.

### 5. Rapports de Conformité
Générer des rapports pour l'audit financier et la conformité budgétaire.

## Modèles de Données

### CloudResource
- `id`: Identifiant unique
- `name`: Nom de la ressource
- `type`: Type (compute, storage, database, network, analytics)
- `provider`: Fournisseur cloud (AWS, Azure, GCP)
- `region`: Région de déploiement
- `tags`: Tags personnalisés
- `metadata`: Métadonnées supplémentaires
- `status`: État (active, stopped, terminated)

### CostData
- `resource_id`: Identifiant de la ressource
- `daily_cost`: Coût journalier
- `monthly_cost`: Coût mensuel
- `currency`: Devise (défaut: USD)
- `details`: Détails de breakeven (compute, network, storage)

### UsageMetric
- `resource_id`: Identifiant de la ressource
- `metric_name`: Nom de la métrique (cpu_usage, memory_usage, etc.)
- `value`: Valeur mesurée
- `unit`: Unité (percent, MB, ms, count, etc.)

### Budget
- `id`: Identifiant unique
- `name`: Nom du budget
- `monthly_limit`: Limite mensuelle en USD
- `spent_amount`: Montant actuel dépensé
- `alert_threshold`: Seuil d'alerte (0-1, ex: 0.8 = 80%)
- `resources`: Liste des ressources associées

### Alert
- `id`: Identifiant unique
- `title`: Titre de l'alerte
- `message`: Message détaillé
- `severity`: Sévérité (info, warning, critical)
- `resource_id`: Ressource associée (optionnel)
- `acknowledged`: Statut d'accusé de réception

### Recommendation
- `id`: Identifiant unique
- `resource_id`: Ressource concernée
- `title`: Titre de la recommandation
- `description`: Description détaillée
- `estimated_savings`: Économies estimées en USD
- `priority`: Priorité (high, medium, low)
- `action`: Action recommandée

## Contribution

Les contributions sont bienvenues ! Veuillez :

1. Fork le repository
2. Créer une branche pour votre fonctionnalité
3. Committer vos changements
4. Push vers votre branche
5. Créer une Pull Request

## Licence

MIT License - Voir le fichier LICENSE pour les détails.

## Support

Pour les questions, les bug reports ou les demandes de fonctionnalités, veuillez créer une issue sur GitHub.
