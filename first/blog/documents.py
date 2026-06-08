from django_elasticsearch_dsl import Document
from django_elasticsearch_dsl.registries import registry
from .models import Chaivarity

@registry.register_document
class ChaivarityDocument(Document):
    class Index:
        # Name of the Elasticsearch index
        name = 'chaivarities'
        # See Elasticsearch Indices API (@@@) for available settings
        settings = {'number_of_shards': 1,
                    'number_of_replicas': 0}

    class Django:
        model = Chaivarity # The model associated with this Document

        # The fields of the model you want to be indexed in Elasticsearch
        fields = [
            'name',
            'chai_type',
            'description',
            'date_added',
        ]
