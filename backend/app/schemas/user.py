from app.schemas import ma
from app.models import User, UserPreference
from marshmallow import Schema, fields, validate, validates, ValidationError


class UserPreferenceSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = UserPreference
        load_instance = True
        exclude = ("id", "user_id")
    
    # All fields optional on load since user fills gradually
    vegetarian = fields.Bool(load_default=False)
    vegan = fields.Bool(load_default=False)
    halal = fields.Bool(load_default=False)
    gluten_free = fields.Bool(load_default=False)
    allergens = fields.String(allow_none=True, load_default=None)
    preferred_cuisines = fields.String(allow_none=True, load_default=None)
    breakfast = fields.Bool(load_default=True)
    lunch = fields.Bool(load_default=True)
    dinner = fields.Bool(load_default=True)
    spice_tolerance = fields.Int(load_default=3, validate=validate.Range(min=1, max=5))
    budget_min = fields.Float(allow_none=True, load_default=None)
    budget_max = fields.Float(allow_none=True, load_default=None)
    preference_vector = fields.String(allow_none=True, load_default=None)


class UserPublicSchema(ma.SQLAlchemyAutoSchema):
    """Public user schema - for other users' profiles"""
    class Meta:
        model = User
        load_instance = True
        exclude = ("password_hash", "role", "is_active", "first_name", "last_name", 
                   "phone", "date_of_birth", "gender", "bio", "default_address", 
                   "city", "country", "zip_code", "profile_completed")
    
    id = fields.Int(dump_only=True)
    username = fields.String(dump_only=True)
    avatar_url = fields.String(dump_only=True, allow_none=True)
    created_at = fields.DateTime(dump_only=True)


class UserPrivateSchema(Schema):
    """Private user schema - for logged-in user's own profile"""
    id = fields.Int(dump_only=True)
    email = fields.Email(required=True)
    role = fields.String(dump_only=True)
    is_active = fields.Bool(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    username = fields.String(dump_only=True)
    bio = fields.String(allow_none=True)
    gender = fields.String(allow_none=True)
    city = fields.String(allow_none=True)
    country = fields.String(allow_none=True)
    isAdmin = fields.Method('get_is_admin')
    firstName = fields.Method('get_first_name')
    lastName = fields.Method('get_last_name')
    phone = fields.Method('get_phone')
    defaultAddress = fields.Method('get_default_address')
    zipCode = fields.Method('get_zip_code')
    dateOfBirth = fields.Method('get_date_of_birth')
    avatarUrl = fields.Method('get_avatar_url')
    profileCompleted = fields.Method('get_profile_completed')
    preferences = fields.Method('get_preferences')
    
    def get_is_admin(self, obj):
        return obj.role == 'admin'
    
    def get_first_name(self, obj):
        return getattr(obj, 'first_name', None)
    
    def get_last_name(self, obj):
        return getattr(obj, 'last_name', None)
    
    def get_phone(self, obj):
        return getattr(obj, 'phone', None)
    
    def get_default_address(self, obj):
        return getattr(obj, 'default_address', None)
    
    def get_zip_code(self, obj):
        return getattr(obj, 'zip_code', None)
    
    def get_date_of_birth(self, obj):
        return getattr(obj, 'date_of_birth', None)
    
    def get_avatar_url(self, obj):
        return getattr(obj, 'avatar_url', None)
    
    def get_profile_completed(self, obj):
        return getattr(obj, 'profile_completed', None)
    
    def get_preferences(self, obj):
        if hasattr(obj, 'preferences') and obj.preferences:
            return user_preference_schema.dump(obj.preferences)
        return None


class UserRegistrationSchema(Schema):
    """Schema for user registration with validation"""
    firstName = fields.String(
        required=True, 
        validate=validate.Length(min=1, max=50, error="First name is required"),
        data_key="firstName"
    )
    lastName = fields.String(
        required=True, 
        validate=validate.Length(min=1, max=50, error="Last name is required"),
        data_key="lastName"
    )
    email = fields.Email(
        required=True, 
        error_messages={"invalid": "Please provide a valid email address"}
    )
    password = fields.String(
        required=True, 
        validate=validate.Length(min=8, error="Password must be at least 8 characters"),
        load_only=True
    )
    confirmPassword = fields.String(
        required=True, 
        data_key="confirmPassword",
        load_only=True
    )
    
    @validates("confirmPassword")
    def validate_confirm_password(self, value):
        if value != self.context.get("password"):
            raise ValidationError("Passwords do not match")


class UserLoginSchema(Schema):
    """Schema for user login"""
    email = fields.Email(
        required=True,
        error_messages={"invalid": "Please provide a valid email address"}
    )
    password = fields.String(
        required=True,
        error_messages={"required": "Password is required"}
    )


class UserProfileUpdateSchema(Schema):
    """Schema for partial profile updates - all fields optional"""
    firstName = fields.String(data_key="firstName", allow_none=True)
    lastName = fields.String(data_key="lastName", allow_none=True)
    phone = fields.String(allow_none=True)
    dateOfBirth = fields.Date(data_key="dateOfBirth", allow_none=True)
    gender = fields.String(allow_none=True)
    defaultAddress = fields.String(data_key="defaultAddress", allow_none=True)
    city = fields.String(allow_none=True)
    country = fields.String(allow_none=True)
    bio = fields.String(allow_none=True)
    avatarUrl = fields.String(data_key="avatarUrl", allow_none=True)


user_preference_schema = UserPreferenceSchema()
user_preferences_schema = UserPreferenceSchema(many=True)
user_public_schema = UserPublicSchema()
user_private_schema = UserPrivateSchema()
user_registration_schema = UserRegistrationSchema()
user_login_schema = UserLoginSchema()
user_profile_update_schema = UserProfileUpdateSchema()