import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  SafeAreaView,
  StatusBar,
  Alert,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface UserProfile {
  id: string;
  name: string;
  age: number;
  gastritis_severity: 'mild' | 'moderate' | 'severe';
  food_allergies: string[];
  dietary_restrictions: string[];
  preferred_foods: string[];
  disliked_foods: string[];
}

interface MealRecommendation {
  id: string;
  user_id: string;
  date: string;
  meal_type: 'breakfast' | 'lunch' | 'dinner' | 'snack';
  foods: string[];
  recipe: string;
  calories: number;
  gastritis_score: number;
  preparation_time: number;
  ai_generated: boolean;
}

interface DashboardStats {
  todayMeals: number;
  weeklyAverage: number;
  symptomFreeDays: number;
}

export default function Index() {
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [todayRecommendations, setTodayRecommendations] = useState<MealRecommendation[]>([]);
  const [dashboardStats, setDashboardStats] = useState<DashboardStats>({
    todayMeals: 0,
    weeklyAverage: 0,
    symptomFreedays: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadUserData();
  }, []);

  const loadUserData = async () => {
    try {
      setLoading(true);
      
      // Try to load user profile
      const profileResponse = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/profile`);
      if (profileResponse.ok) {
        const profile = await profileResponse.json();
        setUserProfile(profile);
        
        // Load today's meal recommendations
        const mealsResponse = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/recommendations/history`);
        if (mealsResponse.ok) {
          const meals = await mealsResponse.json();
          const today = new Date().toISOString().split('T')[0];
          const todayMeals = meals.filter((meal: MealRecommendation) => 
            meal.date === today
          );
          setTodayRecommendations(todayMeals);
          
          // Update stats
          setDashboardStats({
            todayMeals: todayMeals.length,
            weeklyAverage: Math.round(meals.length / 7),
            symptomFreeDay: 5, // Placeholder
          });
        }
      }
    } catch (error) {
      console.error('Error loading user data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getMealRecommendation = async (mealType: 'breakfast' | 'lunch' | 'dinner' | 'snack') => {
    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/recommendations/${mealType}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          meal_type: mealType,
          preferences: null
        }),
      });

      if (response.ok) {
        const recommendation = await response.json();
        
        // Show recommendation to user
        Alert.alert(
          `${mealType.charAt(0).toUpperCase() + mealType.slice(1)} Recommendation`,
          `Foods: ${recommendation.foods.join(', ')}\n\nRecipe: ${recommendation.recipe}\n\nCalories: ${recommendation.calories}\nPrep time: ${recommendation.preparation_time} minutes\nGastritis Score: ${recommendation.gastritis_score}/10`,
          [
            { text: 'Got it!', style: 'default' }
          ]
        );
        
        // Refresh recommendations
        loadUserData();
      } else {
        Alert.alert('Error', 'Failed to get meal recommendation. Please try again.');
      }
    } catch (error) {
      console.error('Error getting meal recommendation:', error);
      Alert.alert('Error', 'Network error. Please check your connection.');
    }
  };

  const navigateToSetup = () => {
    // For now, we'll show an alert. In a full app, this would navigate to a setup screen
    Alert.alert(
      'Setup Profile',
      'Profile setup will be available in the next update. For now, enjoy the demo with default settings!',
      [{ text: 'OK' }]
    );
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <StatusBar barStyle="light-content" backgroundColor="#2E7D32" />
        <View style={styles.loadingContainer}>
          <Text style={styles.loadingText}>Loading your gastritis diet app...</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#2E7D32" />
      
      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.headerTitle}>Gastritis Diet Helper</Text>
          <Text style={styles.headerSubtitle}>
            {userProfile ? `Hello, ${userProfile.name}!` : 'Welcome to your health journey'}
          </Text>
        </View>
        <TouchableOpacity onPress={navigateToSetup} style={styles.profileButton}>
          <Ionicons name="person-circle-outline" size={32} color="#FFFFFF" />
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        
        {/* Dashboard Stats */}
        <View style={styles.statsContainer}>
          <Text style={styles.sectionTitle}>Today's Overview</Text>
          <View style={styles.statsGrid}>
            <View style={styles.statCard}>
              <Ionicons name="restaurant-outline" size={24} color="#4CAF50" />
              <Text style={styles.statNumber}>{dashboardStats.todayMeals}</Text>
              <Text style={styles.statLabel}>Meals Today</Text>
            </View>
            <View style={styles.statCard}>
              <Ionicons name="trending-up-outline" size={24} color="#2196F3" />
              <Text style={styles.statNumber}>{dashboardStats.weeklyAverage}</Text>
              <Text style={styles.statLabel}>Weekly Avg</Text>
            </View>
            <View style={styles.statCard}>
              <Ionicons name="happy-outline" size={24} color="#FF9800" />
              <Text style={styles.statNumber}>{dashboardStats.symptomFreedays}</Text>
              <Text style={styles.statLabel}>Good Days</Text>
            </View>
          </View>
        </View>

        {/* Quick Actions - Meal Recommendations */}
        <View style={styles.quickActionsContainer}>
          <Text style={styles.sectionTitle}>Get Meal Recommendations</Text>
          <View style={styles.mealGrid}>
            <TouchableOpacity 
              style={[styles.mealCard, styles.breakfastCard]} 
              onPress={() => getMealRecommendation('breakfast')}
            >
              <Ionicons name="sunny-outline" size={28} color="#FF9800" />
              <Text style={styles.mealCardTitle}>Breakfast</Text>
              <Text style={styles.mealCardSubtitle}>Start your day right</Text>
            </TouchableOpacity>
            
            <TouchableOpacity 
              style={[styles.mealCard, styles.lunchCard]} 
              onPress={() => getMealRecommendation('lunch')}
            >
              <Ionicons name="partly-sunny-outline" size={28} color="#4CAF50" />
              <Text style={styles.mealCardTitle}>Lunch</Text>
              <Text style={styles.mealCardSubtitle}>Midday fuel</Text>
            </TouchableOpacity>
            
            <TouchableOpacity 
              style={[styles.mealCard, styles.dinnerCard]} 
              onPress={() => getMealRecommendation('dinner')}
            >
              <Ionicons name="moon-outline" size={28} color="#3F51B5" />
              <Text style={styles.mealCardTitle}>Dinner</Text>
              <Text style={styles.mealCardSubtitle}>Evening nourishment</Text>
            </TouchableOpacity>
            
            <TouchableOpacity 
              style={[styles.mealCard, styles.snackCard]} 
              onPress={() => getMealRecommendation('snack')}
            >
              <Ionicons name="cafe-outline" size={28} color="#9C27B0" />
              <Text style={styles.mealCardTitle}>Snack</Text>
              <Text style={styles.mealCardSubtitle}>Healthy bites</Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Today's Recommendations */}
        {todayRecommendations.length > 0 && (
          <View style={styles.recommendationsContainer}>
            <Text style={styles.sectionTitle}>Today's Meals</Text>
            {todayRecommendations.map((meal) => (
              <View key={meal.id} style={styles.recommendationCard}>
                <View style={styles.recommendationHeader}>
                  <Text style={styles.recommendationMealType}>
                    {meal.meal_type.charAt(0).toUpperCase() + meal.meal_type.slice(1)}
                  </Text>
                  <View style={styles.recommendationBadge}>
                    <Text style={styles.recommendationBadgeText}>
                      {meal.gastritis_score}/10
                    </Text>
                  </View>
                </View>
                <Text style={styles.recommendationFoods}>
                  {meal.foods.join(', ')}
                </Text>
                <View style={styles.recommendationStats}>
                  <Text style={styles.recommendationStat}>
                    <Ionicons name="flame-outline" size={14} color="#666" /> {meal.calories} cal
                  </Text>
                  <Text style={styles.recommendationStat}>
                    <Ionicons name="time-outline" size={14} color="#666" /> {meal.preparation_time} min
                  </Text>
                  {meal.ai_generated && (
                    <Text style={styles.aiGenerated}>
                      <Ionicons name="sparkles-outline" size={14} color="#4CAF50" /> AI
                    </Text>
                  )}
                </View>
              </View>
            ))}
          </View>
        )}

        {/* Feature Cards */}
        <View style={styles.featuresContainer}>
          <Text style={styles.sectionTitle}>More Features</Text>
          <View style={styles.featureGrid}>
            <TouchableOpacity style={styles.featureCard}>
              <Ionicons name="clipboard-outline" size={32} color="#4CAF50" />
              <Text style={styles.featureTitle}>Track Food</Text>
              <Text style={styles.featureSubtitle}>Log your meals</Text>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.featureCard}>
              <Ionicons name="heart-outline" size={32} color="#F44336" />
              <Text style={styles.featureTitle}>Log Symptoms</Text>
              <Text style={styles.featureSubtitle}>Track how you feel</Text>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.featureCard}>
              <Ionicons name="list-outline" size={32} color="#2196F3" />
              <Text style={styles.featureTitle}>Shopping List</Text>
              <Text style={styles.featureSubtitle}>Get ingredients</Text>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.featureCard}>
              <Ionicons name="book-outline" size={32} color="#FF9800" />
              <Text style={styles.featureTitle}>Learn</Text>
              <Text style={styles.featureSubtitle}>Gastritis info</Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Tips Section */}
        <View style={styles.tipsContainer}>
          <Text style={styles.sectionTitle}>Today's Tip</Text>
          <View style={styles.tipCard}>
            <Ionicons name="bulb-outline" size={24} color="#FF9800" />
            <View style={styles.tipContent}>
              <Text style={styles.tipTitle}>Eat Smaller, Frequent Meals</Text>
              <Text style={styles.tipText}>
                Instead of three large meals, try eating 5-6 smaller meals throughout the day. 
                This reduces stress on your digestive system and helps prevent acid buildup.
              </Text>
            </View>
          </View>
        </View>

      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#2E7D32',
  },
  loadingText: {
    color: '#FFFFFF',
    fontSize: 18,
    textAlign: 'center',
  },
  header: {
    backgroundColor: '#2E7D32',
    paddingHorizontal: 20,
    paddingVertical: 20,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  headerTitle: {
    color: '#FFFFFF',
    fontSize: 24,
    fontWeight: 'bold',
  },
  headerSubtitle: {
    color: '#E8F5E8',
    fontSize: 16,
    marginTop: 4,
  },
  profileButton: {
    padding: 8,
  },
  content: {
    flex: 1,
    paddingHorizontal: 20,
  },
  statsContainer: {
    marginTop: 20,
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#333',
    marginBottom: 16,
  },
  statsGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    flex: 1,
    marginHorizontal: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  statNumber: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333',
    marginTop: 8,
  },
  statLabel: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
    textAlign: 'center',
  },
  quickActionsContainer: {
    marginBottom: 20,
  },
  mealGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  mealCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    width: '48%',
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  breakfastCard: {
    borderLeftWidth: 4,
    borderLeftColor: '#FF9800',
  },
  lunchCard: {
    borderLeftWidth: 4,
    borderLeftColor: '#4CAF50',
  },
  dinnerCard: {
    borderLeftWidth: 4,
    borderLeftColor: '#3F51B5',
  },
  snackCard: {
    borderLeftWidth: 4,
    borderLeftColor: '#9C27B0',
  },
  mealCardTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginTop: 8,
  },
  mealCardSubtitle: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
  },
  recommendationsContainer: {
    marginBottom: 20,
  },
  recommendationCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  recommendationHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  recommendationMealType: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
  },
  recommendationBadge: {
    backgroundColor: '#4CAF50',
    borderRadius: 12,
    paddingHorizontal: 8,
    paddingVertical: 4,
  },
  recommendationBadgeText: {
    color: '#FFFFFF',
    fontSize: 12,
    fontWeight: '600',
  },
  recommendationFoods: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
    fontStyle: 'italic',
  },
  recommendationStats: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  recommendationStat: {
    fontSize: 12,
    color: '#666',
    alignItems: 'center',
  },
  aiGenerated: {
    fontSize: 12,
    color: '#4CAF50',
    fontWeight: '600',
  },
  featuresContainer: {
    marginBottom: 20,
  },
  featureGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  featureCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    width: '48%',
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  featureTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginTop: 8,
    textAlign: 'center',
  },
  featureSubtitle: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
    textAlign: 'center',
  },
  tipsContainer: {
    marginBottom: 40,
  },
  tipCard: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 16,
    flexDirection: 'row',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  tipContent: {
    flex: 1,
    marginLeft: 12,
  },
  tipTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
    marginBottom: 4,
  },
  tipText: {
    fontSize: 14,
    color: '#666',
    lineHeight: 20,
  },
});