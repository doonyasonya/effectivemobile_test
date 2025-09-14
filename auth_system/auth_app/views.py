from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate
from .models import User, AccessRule, BusinessElement
from .serializers import UserSerializer, UserUpdateSerializer, AccessRuleSerializer
from .permissions import HasPermission


MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Product A', 'owner_id': 1},
    {'id': 2, 'name': 'Product B', 'owner_id': 2},
]
MOCK_ORDERS = [
    {'id': 1, 'item': 'Order 1', 'owner_id': 1},
    {'id': 2, 'item': 'Order 2', 'owner_id': 2},
]


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    email = request.data.get('email')
    password = request.data.get('password')
    user = None
    try:
        user = User.objects.get(email=email)
        if user.check_password(password) and user.is_active:
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            })
    except User.DoesNotExist:
        pass
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def logout(request):
    return Response({'message': 'Logged out successfully'}, status=status.HTTP_200_OK)


@api_view(['PUT', 'DELETE'])
@permission_classes([HasPermission])
def user_update_or_delete(request):
    user = request.user
    if not user:
        return Response(status=status.HTTP_401_UNAUTHORIZED)
    if request.method == 'PUT':
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        user.is_active = False
        user.save()
        return Response({'message': 'Account soft-deleted'}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
@permission_classes([HasPermission])
def rules(request, pk=None):
    if request.method == 'GET':
        if pk:
            try:
                rule = AccessRule.objects.get(pk=pk)
                serializer = AccessRuleSerializer(rule)
                return Response(serializer.data)
            except AccessRule.DoesNotExist:
                return Response(status=status.HTTP_404_NOT_FOUND)
        else:
            rules_list = AccessRule.objects.all()
            serializer = AccessRuleSerializer(rules_list, many=True)
            return Response(serializer.data)
    elif request.method == 'POST':
        serializer = AccessRuleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif pk and request.method in ['PUT', 'DELETE']:
        try:
            rule = AccessRule.objects.get(pk=pk)
            if request.method == 'PUT':
                serializer = AccessRuleSerializer(rule, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            else:
                rule.delete()
                return Response(status=status.HTTP_204_NO_CONTENT)
        except AccessRule.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
    return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
@permission_classes([HasPermission])
def products(request, pk=None):
    user = request.user
    if not user:
        return Response(status=status.HTTP_401_UNAUTHORIZED)
    element_name = 'products'
    try:
        element = BusinessElement.objects.get(name=element_name)
    except BusinessElement.DoesNotExist:
        return Response(status=status.HTTP_403_FORBIDDEN)

    rule = AccessRule.objects.filter(role=user.role, element=element).first()
    if not rule:
        return Response(status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        if pk:
            product = next((p for p in MOCK_PRODUCTS if p['id'] == int(pk)), None)
            if not product:
                return Response(status=status.HTTP_404_NOT_FOUND)
            is_owner = product['owner_id'] == user.id
            can_read = rule.read_permission if is_owner else rule.read_all_permission
            if not can_read:
                return Response(status=status.HTTP_403_FORBIDDEN)
            return Response(product)
        else:
            if rule.read_all_permission:
                return Response(MOCK_PRODUCTS)
            else:
                own_products = [p for p in MOCK_PRODUCTS if p['owner_id'] == user.id]
                return Response(own_products)
    elif request.method == 'POST':
        if not rule.create_permission:
            return Response(status=status.HTTP_403_FORBIDDEN)
        new_id = max([p['id'] for p in MOCK_PRODUCTS], default=0) + 1
        new_product = {'id': new_id, 'name': request.data.get('name', 'New Product'), 'owner_id': user.id}
        MOCK_PRODUCTS.append(new_product)
        return Response(new_product, status=status.HTTP_201_CREATED)
    elif pk and request.method in ['PUT', 'DELETE']:
        product = next((p for p in MOCK_PRODUCTS if p['id'] == int(pk)), None)
        if not product:
            return Response(status=status.HTTP_404_NOT_FOUND)
        is_owner = product['owner_id'] == user.id
        if request.method == 'PUT':
            if is_owner and rule.update_permission or not is_owner and rule.update_all_permission:
                product.update(request.data)
                return Response(product)
        elif request.method == 'DELETE':
            if is_owner and rule.delete_permission or not is_owner and rule.delete_all_permission:
                MOCK_PRODUCTS.remove(product)
                return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(status=status.HTTP_403_FORBIDDEN)
    return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
@permission_classes([HasPermission])
def orders(request, pk=None):
    user = request.user
    if not user:
        return Response(status=status.HTTP_401_UNAUTHORIZED)
    element_name = 'orders'
    try:
        element = BusinessElement.objects.get(name=element_name)
    except BusinessElement.DoesNotExist:
        return Response(status=status.HTTP_403_FORBIDDEN)

    rule = AccessRule.objects.filter(role=user.role, element=element).first()
    if not rule:
        return Response(status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        if pk:
            order = next((o for o in MOCK_ORDERS if o['id'] == int(pk)), None)
            if not order:
                return Response(status=status.HTTP_404_NOT_FOUND)
            is_owner = order['owner_id'] == user.id
            can_read = rule.read_permission if is_owner else rule.read_all_permission
            if not can_read:
                return Response(status=status.HTTP_403_FORBIDDEN)
            return Response(order)
        else:
            if rule.read_all_permission:
                return Response(MOCK_ORDERS)
            else:
                own_orders = [o for o in MOCK_ORDERS if o['owner_id'] == user.id]
                return Response(own_orders)
    elif request.method == 'POST':
        if not rule.create_permission:
            return Response(status=status.HTTP_403_FORBIDDEN)
        new_id = max([o['id'] for o in MOCK_ORDERS], default=0) + 1
        new_order = {'id': new_id, 'item': request.data.get('item', 'New Order'), 'owner_id': user.id}
        MOCK_ORDERS.append(new_order)
        return Response(new_order, status=status.HTTP_201_CREATED)
    elif pk and request.method in ['PUT', 'DELETE']:
        order = next((o for o in MOCK_ORDERS if o['id'] == int(pk)), None)
        if not order:
            return Response(status=status.HTTP_404_NOT_FOUND)
        is_owner = order['owner_id'] == user.id
        if request.method == 'PUT':
            if is_owner and rule.update_permission or not is_owner and rule.update_all_permission:
                order.update(request.data)
                return Response(order)
        elif request.method == 'DELETE':
            if is_owner and rule.delete_permission or not is_owner and rule.delete_all_permission:
                MOCK_ORDERS.remove(order)
                return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(status=status.HTTP_403_FORBIDDEN)
    return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
