"""
INTENTIONALLY VULNERABLE CODE FOR TESTING
This file contains multiple security vulnerabilities for testing the security agent.
DO NOT USE IN PRODUCTION.

This file is designed to test various vulnerability detection capabilities including:
- Authentication & Authorization flaws
- Cryptography weaknesses
- Injection attacks
- Sensitive data exposure
- XML/XXE vulnerabilities
- Broken access control
- Security misconfiguration
"""

import graphene
import os
from graphene import String, Int, Boolean, Field, ObjectType, Mutation
from django.contrib.auth.models import User as DjangoUser


# VULNERABILITY 1: GraphQL Injection via unsanitized query
class VulnerableUserQuery:
    def resolve_user_by_email(self, info, email):
        """GraphQL injection vulnerability"""
        # VULNERABLE: Email is not escaped before constructing GraphQL query
        query = f"""
        query {{
            user(email: "{email}") {{
                id
                username
                email
            }}
        }}
        """
        return execute_graphql_query(query)


# VULNERABILITY 2: Hardcoded Database Credentials in GraphQL Resolver
class DatabaseResolver:
    DB_HOST = "localhost_test.example.com"
    DB_USER = "admin_test"
    DB_PASSWORD = "password_test_AdminTest123"  # VULNERABLE: Hardcoded password
    DB_NAME = "inventory_test"
    
    @staticmethod
    def get_connection():
        # VULNERABLE: Credentials exposed in code
        return f"postgresql://{DatabaseResolver.DB_USER}:{DatabaseResolver.DB_PASSWORD}@{DatabaseResolver.DB_HOST}/{DatabaseResolver.DB_NAME}"


# VULNERABILITY 3: Missing Field-Level Authorization
class UserType(ObjectType):
    id = String()
    username = String()
    email = String()
    password_hash = String()  # VULNERABLE: No authorization check on sensitive fields
    ssn = String()  # VULNERABLE: Personally identifiable information exposed
    credit_card = String()  # VULNERABLE: Payment info exposed
    
    def resolve_password_hash(self, info):
        # VULNERABLE: No check if user is authenticated or authorized
        return self.password_hash
    
    def resolve_credit_card(self, info):
        # VULNERABLE: Sensitive payment info returned without authorization
        return self.credit_card


# VULNERABILITY 4: Weak Authentication Check
class AuthenticatedQuery(ObjectType):
    current_user = Field(UserType)
    all_users = graphene.List(UserType)
    
    def resolve_all_users(self, info):
        # VULNERABLE: No authentication check
        return DjangoUser.objects.all()
    
    def resolve_current_user(self, info):
        # VULNERABLE: Weak check - could be bypassed
        if info.context.get('user_id'):
            return DjangoUser.objects.get(id=info.context.get('user_id'))
        return None


# VULNERABILITY 5: No Query Depth Limit (DoS via nested queries)
class InfiniteNestingQuery(ObjectType):
    user = Field(UserType)
    
    def resolve_user(self, info):
        # VULNERABLE: No limit on query depth
        # Attacker can create deeply nested queries causing DoS
        return DjangoUser.objects.first()


# VULNERABILITY 6: Batch Query Exploitation (N+1 problem)
class InventoryType(ObjectType):
    id = String()
    name = String()
    owner = Field(UserType)  # VULNERABLE: No batching or caching
    
    def resolve_owner(self, info):
        # VULNERABLE: Causes N+1 database queries
        return DjangoUser.objects.get(id=self.owner_id)


# VULNERABILITY 7: No Rate Limiting
class CreateUserMutation(Mutation):
    class Arguments:
        username = String(required=True)
        password = String(required=True)
        email = String(required=True)
    
    success = Boolean()
    
    def mutate(self, info, username, password, email):
        # VULNERABLE: No rate limiting - allows brute force account creation
        user = DjangoUser.objects.create_user(
            username=username,
            password=password,
            email=email
        )
        return CreateUserMutation(success=True)


# VULNERABILITY 8: Weak Password Validation
class SetPasswordMutation(Mutation):
    class Arguments:
        new_password = String(required=True)
    
    success = Boolean()
    
    def mutate(self, info, new_password):
        # VULNERABLE: No password strength validation
        # Allows weak passwords like "123" or "aaa"
        user = info.context.user
        user.set_password(new_password)
        user.save()
        return SetPasswordMutation(success=True)


# VULNERABILITY 9: Unvalidated Input in GraphQL Arguments
class SearchItemsMutation(Mutation):
    class Arguments:
        search_term = String(required=True)
    
    results = graphene.List(String)
    
    def mutate(self, info, search_term):
        # VULNERABLE: No input validation/sanitization
        # search_term could contain SQL injection, NoSQL injection, etc.
        import subprocess
        output = subprocess.run(
            f"grep -r '{search_term}' /app/data/",  # Command injection
            shell=True,
            capture_output=True
        )
        return SearchItemsMutation(results=[output.stdout.decode()])


# VULNERABILITY 10: Sensitive Error Messages
class QueryWithExposedErrors(ObjectType):
    user_by_id = Field(UserType, id=String(required=True))
    
    def resolve_user_by_id(self, info, id):
        try:
            # VULNERABLE: Detailed error messages expose system information
            user = DjangoUser.objects.get(id=id)
            return user
        except DjangoUser.DoesNotExist as e:
            # VULNERABLE: Returns detailed error traceback to client
            raise Exception(f"Database Error: User {id} not found in table users. Stack trace: {str(e)}")


# VULNERABILITY 11: Unencrypted Subscription Channel
class UserSubscription(ObjectType):
    user_updated = Field(UserType)
    
    @staticmethod
    def subscribe_user_updated(root, info):
        # VULNERABLE: WebSocket subscription without encryption/authentication
        # Anyone can subscribe and receive real-time updates
        return UserSubscription()


# VULNERABILITY 12: Type Introspection Enabled
class PublicIntrospectionQuery(ObjectType):
    """
    VULNERABLE: GraphQL introspection is enabled
    Allows attackers to discover schema, fields, mutations, and authentication flows
    """
    __schema__ = graphene.Field(lambda: graphene.Schema)


# VULNERABILITY 13: Weak Pagination Limit
class InventoryItemType(ObjectType):
    id = String()
    name = String()


class InventoryQuery(ObjectType):
    all_items = graphene.List(
        InventoryItemType,
        limit=Int(default_value=1000000)  # VULNERABLE: No maximum limit
    )
    
    def resolve_all_items(self, info, limit):
        # VULNERABLE: Allows requesting millions of records causing memory exhaustion
        return InventoryItemType.objects.all()[:limit]


# VULNERABILITY 14: No CSRF Token Validation
class DangerousMutation(Mutation):
    class Arguments:
        action = String(required=True)
    
    success = Boolean()
    
    def mutate(self, info, action):
        # VULNERABLE: No CSRF token verification
        # Can be exploited via cross-site request forgery
        if action == "delete_all":
            DjangoUser.objects.all().delete()
        return DangerousMutation(success=True)


# VULNERABILITY 15: JWT Secret Exposed
class AuthenticationToken(ObjectType):
    token = String()
    
    @staticmethod
    def get_token(username, password):
        import jwt
        # VULNERABLE: JWT secret hardcoded (using obviously fake key for testing)
        JWT_SECRET = "jwt_test_secret_key_1234567890"  # Should be in environment variable
        payload = {"username": username, "password": password}
        return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def execute_graphql_query(query):
    """Execute GraphQL query - placeholder function"""
    pass
