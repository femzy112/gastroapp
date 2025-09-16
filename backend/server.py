from fastapi import FastAPI, APIRouter, HTTPException, Depends
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, date
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class GastritisSeveity(str, Enum):
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"

class MealType(str, Enum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"

class SymptomSeverity(str, Enum):
    NONE = "none"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"

# Models
class UserProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    age: int
    gastritis_severity: GastritisSeveity
    food_allergies: List[str] = []
    dietary_restrictions: List[str] = []
    preferred_foods: List[str] = []
    disliked_foods: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserProfileCreate(BaseModel):
    name: str
    age: int
    gastritis_severity: GastritisSeveity
    food_allergies: List[str] = []
    dietary_restrictions: List[str] = []
    preferred_foods: List[str] = []
    disliked_foods: List[str] = []

class FoodItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    gastritis_friendly_score: int  # 1-10 scale
    category: str
    description: str
    benefits: List[str] = []
    warnings: List[str] = []
    preparation_tips: List[str] = []

class MealRecommendation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    date: date
    meal_type: MealType
    foods: List[str]
    recipe: str
    calories: int
    gastritis_score: int  # 1-10 how gastritis-friendly
    preparation_time: int  # minutes
    ai_generated: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MealRecommendationCreate(BaseModel):
    meal_type: MealType
    preferences: Optional[Dict[str, Any]] = None

class FoodTracking(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    date: date
    meal_type: MealType
    foods_consumed: List[str]
    portion_size: str
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class FoodTrackingCreate(BaseModel):
    meal_type: MealType
    foods_consumed: List[str]
    portion_size: str
    notes: Optional[str] = None
    date: Optional[date] = None

class SymptomLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    date: date
    time: datetime
    symptoms: Dict[str, SymptomSeverity]  # e.g., {"stomach_pain": "mild", "bloating": "moderate"}
    triggers: List[str] = []  # foods that might have triggered
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SymptomLogCreate(BaseModel):
    symptoms: Dict[str, SymptomSeverity]
    triggers: List[str] = []
    notes: Optional[str] = None
    date: Optional[date] = None
    time: Optional[datetime] = None

class ShoppingList(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    name: str
    items: List[Dict[str, Any]]  # [{"name": "food", "quantity": "2 cups", "category": "vegetables"}]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed: bool = False

class ShoppingListCreate(BaseModel):
    name: str
    items: List[Dict[str, Any]]

class EducationalContent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content: str
    category: str
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

# AI Integration Functions
async def get_ai_meal_recommendation(user_profile: dict, meal_type: str, preferences: dict = None) -> dict:
    """Generate AI-powered meal recommendation for gastritis patient"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Get the API key from environment
        api_key = os.environ.get('EMERGENT_LLM_KEY')
        if not api_key:
            return None
            
        # Create system message for gastritis meal planning
        system_message = f"""You are a specialized nutritionist for gastritis patients. 
        Create meal recommendations that are:
        - Gentle on the stomach
        - Anti-inflammatory
        - Nutritious and balanced
        - Suitable for {user_profile.get('gastritis_severity', 'mild')} gastritis
        
        Avoid: spicy foods, citrus fruits, tomatoes, chocolate, caffeine, alcohol, fried foods, high-fat foods
        Prefer: lean proteins, whole grains, vegetables (non-acidic), low-fat dairy, herbal teas
        
        Always provide a complete recipe with ingredients and preparation steps."""
        
        # Initialize chat
        chat = LlmChat(
            api_key=api_key,
            session_id=f"gastritis_meal_{user_profile.get('id', 'default')}",
            system_message=system_message
        ).with_model("openai", "gpt-4o-mini")
        
        # Create user message
        user_prompt = f"""Generate a {meal_type} recommendation for a gastritis patient with:
        - Severity: {user_profile.get('gastritis_severity', 'mild')}
        - Age: {user_profile.get('age', 'unknown')}
        - Food allergies: {', '.join(user_profile.get('food_allergies', []))}
        - Dietary restrictions: {', '.join(user_profile.get('dietary_restrictions', []))}
        - Preferred foods: {', '.join(user_profile.get('preferred_foods', []))}
        - Disliked foods: {', '.join(user_profile.get('disliked_foods', []))}
        
        Additional preferences: {preferences or 'None'}
        
        Provide response in JSON format:
        {{
            "foods": ["food1", "food2", "food3"],
            "recipe": "Complete recipe with ingredients and steps",
            "calories": estimated_calories,
            "gastritis_score": score_1_to_10,
            "preparation_time": time_in_minutes,
            "benefits": ["benefit1", "benefit2"],
            "tips": ["tip1", "tip2"]
        }}"""
        
        user_message = UserMessage(text=user_prompt)
        response = await chat.send_message(user_message)
        
        # Parse the AI response (basic implementation)
        import json
        try:
            # Try to extract JSON from response
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
        except:
            pass
            
        # Fallback if JSON parsing fails
        return {
            "foods": ["oatmeal", "banana", "herbal tea"],
            "recipe": "Prepare plain oatmeal with sliced banana and herbal tea. Gentle and stomach-friendly.",
            "calories": 300,
            "gastritis_score": 8,
            "preparation_time": 10,
            "benefits": ["Easy to digest", "Anti-inflammatory"],
            "tips": ["Eat slowly", "Avoid adding sugar"]
        }
        
    except Exception as e:
        logger.error(f"AI recommendation error: {str(e)}")
        return None

# Helper function to get current user (simplified for demo)
async def get_current_user():
    # In a real app, this would validate JWT token
    # For now, we'll return a default user ID
    return "default_user"

# API Routes

# User Profile Management
@api_router.post("/profile", response_model=UserProfile)
async def create_user_profile(profile: UserProfileCreate, user_id: str = Depends(get_current_user)):
    profile_dict = profile.dict()
    profile_obj = UserProfile(**profile_dict)
    
    # Check if user already has a profile
    existing_profile = await db.user_profiles.find_one({"id": user_id})
    if existing_profile:
        # Update existing profile
        profile_obj.id = user_id
        profile_obj.updated_at = datetime.utcnow()
        await db.user_profiles.replace_one({"id": user_id}, profile_obj.dict())
    else:
        profile_obj.id = user_id
        await db.user_profiles.insert_one(profile_obj.dict())
    
    return profile_obj

@api_router.get("/profile", response_model=UserProfile)
async def get_user_profile(user_id: str = Depends(get_current_user)):
    profile = await db.user_profiles.find_one({"id": user_id})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return UserProfile(**profile)

# Meal Recommendations
@api_router.post("/recommendations/{meal_type}")
async def get_meal_recommendation(
    meal_type: MealType, 
    preferences: MealRecommendationCreate,
    user_id: str = Depends(get_current_user)
):
    # Get user profile
    profile = await db.user_profiles.find_one({"id": user_id})
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    
    # Try to get AI recommendation first
    ai_recommendation = await get_ai_meal_recommendation(profile, meal_type.value, preferences.preferences)
    
    if ai_recommendation:
        # Create meal recommendation from AI
        # Ensure recipe is a string
        recipe = ai_recommendation.get("recipe", "")
        if isinstance(recipe, dict):
            recipe = str(recipe)
        
        recommendation = MealRecommendation(
            user_id=user_id,
            date=date.today(),
            meal_type=meal_type,
            foods=ai_recommendation.get("foods", []),
            recipe=recipe,
            calories=ai_recommendation.get("calories", 0),
            gastritis_score=ai_recommendation.get("gastritis_score", 5),
            preparation_time=ai_recommendation.get("preparation_time", 30),
            ai_generated=True
        )
    else:
        # Fallback to predefined recommendations
        fallback_meals = {
            "breakfast": {
                "foods": ["oatmeal", "banana", "chamomile tea"],
                "recipe": "Prepare plain oatmeal with sliced banana. Steep chamomile tea for 5 minutes.",
                "calories": 300,
                "gastritis_score": 9,
                "preparation_time": 10
            },
            "lunch": {
                "foods": ["grilled chicken breast", "white rice", "steamed carrots"],
                "recipe": "Grill chicken breast with minimal seasoning. Serve with plain white rice and steamed carrots.",
                "calories": 450,
                "gastritis_score": 8,
                "preparation_time": 25
            },
            "dinner": {
                "foods": ["baked fish", "mashed potatoes", "green beans"],
                "recipe": "Bake white fish with herbs. Serve with plain mashed potatoes and steamed green beans.",
                "calories": 400,
                "gastritis_score": 8,
                "preparation_time": 30
            },
            "snack": {
                "foods": ["crackers", "herbal tea"],
                "recipe": "Plain crackers with ginger or chamomile tea.",
                "calories": 150,
                "gastritis_score": 7,
                "preparation_time": 5
            }
        }
        
        meal_data = fallback_meals.get(meal_type.value, fallback_meals["snack"])
        recommendation = MealRecommendation(
            user_id=user_id,
            date=date.today(),
            meal_type=meal_type,
            foods=meal_data["foods"],
            recipe=meal_data["recipe"],
            calories=meal_data["calories"],
            gastritis_score=meal_data["gastritis_score"],
            preparation_time=meal_data["preparation_time"],
            ai_generated=False
        )
    
    # Save recommendation to database
    recommendation_dict = recommendation.dict()
    # Convert date to string for MongoDB serialization
    if isinstance(recommendation_dict.get('date'), date):
        recommendation_dict['date'] = recommendation_dict['date'].isoformat()
    await db.meal_recommendations.insert_one(recommendation_dict)
    
    return recommendation

@api_router.get("/recommendations/history")
async def get_meal_history(user_id: str = Depends(get_current_user)):
    recommendations = await db.meal_recommendations.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(50).to_list(50)
    
    return [MealRecommendation(**rec) for rec in recommendations]

# Food Tracking
@api_router.post("/food-tracking", response_model=FoodTracking)
async def track_food(tracking: FoodTrackingCreate, user_id: str = Depends(get_current_user)):
    tracking_dict = tracking.dict()
    if not tracking_dict.get("date"):
        tracking_dict["date"] = date.today()
    
    tracking_obj = FoodTracking(user_id=user_id, **tracking_dict)
    tracking_dict_db = tracking_obj.dict()
    # Convert date to string for MongoDB serialization
    if isinstance(tracking_dict_db.get('date'), date):
        tracking_dict_db['date'] = tracking_dict_db['date'].isoformat()
    await db.food_tracking.insert_one(tracking_dict_db)
    
    return tracking_obj

@api_router.get("/food-tracking")
async def get_food_tracking(user_id: str = Depends(get_current_user)):
    tracking_records = await db.food_tracking.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(100).to_list(100)
    
    return [FoodTracking(**record) for record in tracking_records]

# Symptom Logging
@api_router.post("/symptoms", response_model=SymptomLog)
async def log_symptoms(symptom: SymptomLogCreate, user_id: str = Depends(get_current_user)):
    symptom_dict = symptom.dict()
    if not symptom_dict.get("date"):
        symptom_dict["date"] = date.today()
    if not symptom_dict.get("time"):
        symptom_dict["time"] = datetime.utcnow()
    
    symptom_obj = SymptomLog(user_id=user_id, **symptom_dict)
    symptom_dict_db = symptom_obj.dict()
    # Convert date to string for MongoDB serialization
    if isinstance(symptom_dict_db.get('date'), date):
        symptom_dict_db['date'] = symptom_dict_db['date'].isoformat()
    await db.symptom_logs.insert_one(symptom_dict_db)
    
    return symptom_obj

@api_router.get("/symptoms")
async def get_symptoms(user_id: str = Depends(get_current_user)):
    symptoms = await db.symptom_logs.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(100).to_list(100)
    
    return [SymptomLog(**symptom) for symptom in symptoms]

# Shopping Lists
@api_router.post("/shopping-lists", response_model=ShoppingList)
async def create_shopping_list(shopping_list: ShoppingListCreate, user_id: str = Depends(get_current_user)):
    list_dict = shopping_list.dict()
    list_obj = ShoppingList(user_id=user_id, **list_dict)
    await db.shopping_lists.insert_one(list_obj.dict())
    
    return list_obj

@api_router.get("/shopping-lists")
async def get_shopping_lists(user_id: str = Depends(get_current_user)):
    lists = await db.shopping_lists.find(
        {"user_id": user_id}
    ).sort("created_at", -1).to_list(50)
    
    return [ShoppingList(**list_item) for list_item in lists]

@api_router.post("/shopping-lists/generate")
async def generate_shopping_list_from_meals(user_id: str = Depends(get_current_user)):
    # Get recent meal recommendations
    recent_meals = await db.meal_recommendations.find(
        {"user_id": user_id}
    ).sort("created_at", -1).limit(7).to_list(7)
    
    # Extract ingredients
    all_foods = []
    for meal in recent_meals:
        all_foods.extend(meal.get("foods", []))
    
    # Create shopping list items
    shopping_items = []
    food_counts = {}
    
    for food in all_foods:
        if food in food_counts:
            food_counts[food] += 1
        else:
            food_counts[food] = 1
    
    for food, count in food_counts.items():
        shopping_items.append({
            "name": food,
            "quantity": f"{count} servings",
            "category": "gastritis-friendly",
            "checked": False
        })
    
    # Create shopping list
    shopping_list = ShoppingList(
        user_id=user_id,
        name=f"Gastritis Meal Plan - {date.today()}",
        items=shopping_items
    )
    
    await db.shopping_lists.insert_one(shopping_list.dict())
    return shopping_list

# Educational Content
@api_router.get("/education")
async def get_educational_content():
    # For now, return static educational content
    content = [
        {
            "id": "1",
            "title": "Understanding Gastritis",
            "content": "Gastritis is inflammation of the stomach lining. Diet plays a crucial role in managing symptoms and promoting healing.",
            "category": "basics",
            "tags": ["gastritis", "basics", "symptoms"]
        },
        {
            "id": "2", 
            "title": "Foods to Avoid with Gastritis",
            "content": "Avoid spicy foods, citrus fruits, tomatoes, chocolate, caffeine, alcohol, fried foods, and high-fat foods as they can irritate the stomach lining.",
            "category": "diet",
            "tags": ["diet", "avoid", "triggers"]
        },
        {
            "id": "3",
            "title": "Gastritis-Friendly Foods",
            "content": "Choose lean proteins, whole grains, non-acidic vegetables, low-fat dairy, and herbal teas. These foods are gentle on the stomach.",
            "category": "diet", 
            "tags": ["diet", "safe-foods", "healing"]
        },
        {
            "id": "4",
            "title": "Meal Timing and Portion Control",
            "content": "Eat smaller, more frequent meals throughout the day. Avoid eating large meals that can put stress on your digestive system.",
            "category": "lifestyle",
            "tags": ["meals", "timing", "portions"]
        }
    ]
    
    return content

# Health check endpoints
@api_router.get("/")
async def root():
    return {"message": "Gastritis Diet App API", "status": "healthy"}

@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()