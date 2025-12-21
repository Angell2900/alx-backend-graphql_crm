import graphene
from graphene_django import DjangoObjectType
from graphene_django.filter import DjangoFilterConnectionField
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Customer, Product, Order
from .filters import CustomerFilter, ProductFilter, OrderFilter

class CustomerType(DjangoObjectType):
    class Meta:
        model = Customer
        fields = '__all__'

class ProductType(DjangoObjectType):
    class Meta:
        model = Product
        fields = '__all__'

class OrderType(DjangoObjectType):
    class Meta:
        model = Order
        fields = '__all__'

# Mutation Input Types
class CustomerInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    email = graphene.String(required=True)
    phone = graphene.String()

class ProductInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    price = graphene.Decimal(required=True)
    stock = graphene.Int()

class OrderInput(graphene.InputObjectType):
    customer_id = graphene.ID(required=True)
    product_ids = graphene.List(graphene.ID, required=True)
    order_date = graphene.DateTime()

# Mutations
class CreateCustomer(graphene.Mutation):
    class Arguments:
        input = CustomerInput(required=True)

    customer = graphene.Field(CustomerType)
    message = graphene.String()
    errors = graphene.List(graphene.String)

    def mutate(root, info, input):
        try:
            customer = Customer(
                name=input.name,
                email=input.email,
                phone=input.phone
            )
            customer.full_clean()
            customer.save()
            return CreateCustomer(customer=customer, message="Customer created successfully", errors=[])
        except ValidationError as e:
            return CreateCustomer(customer=None, message=None, errors=[str(e)])
        except Exception as e:
            return CreateCustomer(customer=None, message=None, errors=[str(e)])

class BulkCreateCustomers(graphene.Mutation):
    class Arguments:
        input = graphene.List(CustomerInput, required=True)

    customers = graphene.List(CustomerType)
    errors = graphene.List(graphene.String)

    def mutate(root, info, input):
        customers = []
        errors = []
        
        try:
            with transaction.atomic():
                for customer_data in input:
                    try:
                        customer = Customer(
                            name=customer_data.name,
                            email=customer_data.email,
                            phone=customer_data.phone
                        )
                        customer.full_clean()
                        customer.save()
                        customers.append(customer)
                    except ValidationError as e:
                        errors.append(f"{customer_data.email}: {str(e)}")
                    except Exception as e:
                        errors.append(f"{customer_data.email}: {str(e)}")
        except Exception as e:
            errors.append(str(e))

        return BulkCreateCustomers(customers=customers, errors=errors)

class CreateProduct(graphene.Mutation):
    class Arguments:
        input = ProductInput(required=True)

    product = graphene.Field(ProductType)
    errors = graphene.List(graphene.String)

    def mutate(root, info, input):
        try:
            product = Product(
                name=input.name,
                price=input.price,
                stock=input.stock or 0
            )
            product.full_clean()
            product.save()
            return CreateProduct(product=product, errors=[])
        except ValidationError as e:
            return CreateProduct(product=None, errors=[str(e)])
        except Exception as e:
            return CreateProduct(product=None, errors=[str(e)])

class CreateOrder(graphene.Mutation):
    class Arguments:
        input = OrderInput(required=True)

    order = graphene.Field(OrderType)
    errors = graphene.List(graphene.String)

    def mutate(root, info, input):
        errors = []
        try:
            customer = Customer.objects.get(id=input.customer_id)
        except Customer.DoesNotExist:
            return CreateOrder(order=None, errors=["Customer not found"])

        if not input.product_ids:
            return CreateOrder(order=None, errors=["At least one product is required"])

        try:
            products = Product.objects.filter(id__in=input.product_ids)
            if len(products) != len(input.product_ids):
                return CreateOrder(order=None, errors=["One or more products not found"])

            order = Order(
                customer=customer,
                order_date=input.order_date
            )
            order.save()
            order.products.set(products)
            order.total_amount = order.calculate_total()
            order.save()
            return CreateOrder(order=order, errors=[])
        except Exception as e:
            return CreateOrder(order=None, errors=[str(e)])

class Mutation(graphene.ObjectType):
    create_customer = CreateCustomer.Field()
    bulk_create_customers = BulkCreateCustomers.Field()
    create_product = CreateProduct.Field()
    create_order = CreateOrder.Field()

class Query(graphene.ObjectType):
    all_customers = DjangoFilterConnectionField(CustomerType, filterset_class=CustomerFilter)
    all_products = DjangoFilterConnectionField(ProductType, filterset_class=ProductFilter)
    all_orders = DjangoFilterConnectionField(OrderType, filterset_class=OrderFilter)
    
    customer = graphene.Field(CustomerType, id=graphene.ID(required=True))
    product = graphene.Field(ProductType, id=graphene.ID(required=True))
    order = graphene.Field(OrderType, id=graphene.ID(required=True))

    def resolve_customer(root, info, id):
        return Customer.objects.get(id=id)

    def resolve_product(root, info, id):
        return Product.objects.get(id=id)

    def resolve_order(root, info, id):
        return Order.objects.get(id=id)
