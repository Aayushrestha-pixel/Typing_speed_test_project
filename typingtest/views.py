from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import TestResult
import json
import random
import google.generativeai as genai
from django.conf import settings

# Sample texts for different difficulties
EASY_TEXTS = [
    "the quick brown fox jumps over the lazy dog",
    "she sells sea shells by the sea shore",
    "a journey of thousand miles begins with single step",
    "practice makes perfect when you keep trying hard",
    "life is what happens when you are busy making plans",
]

MEDIUM_TEXTS = [
    "The sun was setting behind the mountains, casting a golden glow.",
    "Learning new skills requires patience, dedication, and consistent practice.",
    "Technology has transformed the way we communicate and work together.",
    "Dreams become reality through hard work and determination every day.",
    "Nature provides us with beauty, resources, and endless inspiration daily.",
]

HARD_TEXTS = [
    "Success isn't always about greatness; it's about consistency, dedication, and hard work!",
    "The only way to do great work is to love what you do, every single day.",
    "Innovation distinguishes between a leader and a follower in today's world.",
    "Your time is limited, so don't waste it living someone else's life completely.",
    "Believe you can and you're halfway there; confidence changes everything dramatically!",
]

EXPERT_TEXTS = [
    "Albert Einstein once said, 'Imagination is more important than knowledge.' (1879-1955)",
    "JavaScript's Array.prototype.map() function transforms elements: [1,2,3].map(x => x*2);",
    "The URL https://example.com/api?key=ABC123&id=456 contains query parameters!",
    "Python's f-strings: print(f'Hello {name}! You scored {score:.2f}% today.')",
    "Shakespeare wrote: 'To be, or not to be: that is the question.' - Hamlet, Act III",
]

def get_random_text(difficulty):
    """Get random text based on difficulty"""
    if difficulty == 'easy':
        return random.choice(EASY_TEXTS)
    elif difficulty == 'medium':
        return random.choice(MEDIUM_TEXTS)
    elif difficulty == 'hard':
        return random.choice(HARD_TEXTS)
    elif difficulty == 'expert':
        return random.choice(EXPERT_TEXTS)
    return random.choice(MEDIUM_TEXTS)

def home(request):
    """Home page view"""
    return render(request, 'typingtest/home.html')

def test_page(request):
    """Main typing test page"""
    difficulty = request.GET.get('difficulty', 'medium')
    time_limit = int(request.GET.get('time', 30))
    custom_text = request.GET.get('custom_text', '')
    
    if custom_text:
        test_text = custom_text
    else:
        test_text = get_random_text(difficulty)
    
    context = {
        'difficulty': difficulty,
        'time_limit': time_limit,
        'test_text': test_text,
    }
    return render(request, 'typingtest/test.html', context)

@csrf_exempt
def save_result(request):
    """Save test results and get AI feedback"""
    if request.method == 'POST':
        data = json.loads(request.body)
        
        # Calculate metrics
        wpm = float(data.get('wpm', 0))
        accuracy = float(data.get('accuracy', 0))
        difficulty = data.get('difficulty', 'medium')
        time_limit = int(data.get('time_limit', 30))
        total_words = int(data.get('total_words', 0))
        correct_words = int(data.get('correct_words', 0))
        incorrect_words = int(data.get('incorrect_words', 0))
        total_characters = int(data.get('total_characters', 0))
        correct_characters = int(data.get('correct_characters', 0))
        
        # Get AI feedback
        ai_feedback = get_ai_feedback(wpm, accuracy, difficulty)
        
        # Save to database
        result = TestResult.objects.create(
            difficulty=difficulty,
            time_limit=time_limit,
            wpm=wpm,
            accuracy=accuracy,
            total_words=total_words,
            correct_words=correct_words,
            incorrect_words=incorrect_words,
            total_characters=total_characters,
            correct_characters=correct_characters,
            ai_feedback=ai_feedback
        )
        
        return JsonResponse({
            'success': True,
            'result_id': result.id,
            'ai_feedback': ai_feedback
        })
    
    return JsonResponse({'success': False})

def get_ai_feedback(wpm, accuracy, difficulty):
    """Get AI feedback using Gemini API"""
    try:
        
        genai.configure(api_key='AIzaSyDd9UwZhFftHdTryNeZCw_OIewguyIjAL0')
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        Provide constructive feedback for a typing test result:
        - WPM: {wpm}
        - Accuracy: {accuracy}%
        - Difficulty: {difficulty}
        
        Give 2-3 sentences of encouraging, actionable feedback. Focus on what they did well 
        and one specific tip to improve. Keep it friendly and motivating.
        """
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        # Fallback feedback if API fails
        return generate_fallback_feedback(wpm, accuracy, difficulty)

def generate_fallback_feedback(wpm, accuracy, difficulty):
    """Generate simple feedback without AI"""
    if accuracy >= 95 and wpm >= 60:
        return "Excellent work! Your speed and accuracy are outstanding. Keep practicing to maintain this level!"
    elif accuracy >= 90 and wpm >= 40:
        return "Great job! You're typing with good speed and accuracy. Try to gradually increase your speed while maintaining accuracy."
    elif accuracy >= 80:
        return "Good effort! Focus on accuracy first, then work on building speed. Try to look at the screen more than the keyboard."
    else:
        return "Keep practicing! Start slow and focus on typing accurately. Speed will come naturally with consistent practice."

def results(request, result_id):
    """Display test results"""
    result = TestResult.objects.get(id=result_id)
    
    # Get recent results for chart
    recent_results = TestResult.objects.all()[:10]
    
    chart_data = {
        'labels': [r.created_at.strftime('%m/%d %H:%M') for r in reversed(recent_results)],
        'wpm_data': [r.wpm for r in reversed(recent_results)],
        'accuracy_data': [r.accuracy for r in reversed(recent_results)],
    }
    
    context = {
        'result': result,
        'chart_data': json.dumps(chart_data),
    }
    return render(request, 'typingtest/results.html', context)

def history(request):
    """View all test history"""
    results = TestResult.objects.all()[:20]
    
    context = {
        'results': results,
    }
    return render(request, 'typingtest/history.html', context)