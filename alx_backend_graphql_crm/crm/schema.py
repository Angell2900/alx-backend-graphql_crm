import graphene
from graphene_django import DjangoObjectType
from .models import Customer

class CustomerType(DjangoObjectType):
    class Meta:
        model = Customer
        fields = ('id', 'name', 'email')

class Query(graphene.ObjectType):
    customers = graphene.List(CustomerType)
    
    def resolve_customers(self, info):
        return Customer.objects.all()
