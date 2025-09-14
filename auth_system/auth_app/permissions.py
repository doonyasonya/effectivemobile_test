from rest_framework.permissions import BasePermission
from .models import AccessRule, BusinessElement


class HasPermission(BasePermission):
    """
    Кастомная проверка разрешений на основе ролей и правил доступа
    """
    
    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        
        if not user or not user.is_active:
            return False

        # Определяем бизнес-элемент из URL
        element_name = self._extract_element_name(request.path)
        
        if not element_name:
            return False

        # Получаем бизнес-элемент
        try:
            element = BusinessElement.objects.get(name=element_name)
        except BusinessElement.DoesNotExist:
            return False

        # Специальная обработка для rules - только админы
        if element_name == 'rules':
            is_admin = user.role and user.role.name == 'admin'
            return is_admin

        # Определяем действие на основе HTTP метода
        action = self._get_action_from_method(request.method)
        
        # Получаем правило доступа
        rule = AccessRule.objects.filter(
            role=user.role, element=element
        ).first()
        
        if not rule:
            return False

        # Проверяем разрешения
        own_permission = f"{action}_permission"
        all_permission = f"{action}_all_permission"
        
        has_own = getattr(rule, own_permission, False)
        has_all = getattr(rule, all_permission, False)
        
        return has_own or has_all
    
    def _extract_element_name(self, path):
        """
        Извлекаем имя бизнес-элемента из URL
        """
        path_parts = [part for part in path.split('/') if part]
        known_elements = ['products', 'orders', 'users', 'rules']
        
        for part in path_parts:
            if part in known_elements:
                return part
        return None
    
    def _get_action_from_method(self, method):
        """
        Преобразуем HTTP метод в действие
        """
        action_map = {
            'GET': 'read',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        return action_map.get(method.upper(), 'read')


class IsAdminUser(BasePermission):
    """
    Проверяет, что пользователь является администратором
    """
    
    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        return (user and user.is_active and user.role and 
                user.role.name == 'admin')
