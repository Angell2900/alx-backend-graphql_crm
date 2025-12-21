import graphene
from crm.schema import Query

schema = graphene.Schema(query=Query)
