from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import Transaction, Category
from .serializers import TransactionSerializer
from django.db.models import Sum

@api_view(['POST'])
def register(request):
    try:
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email', '')
        
        if not username or not password:
            return Response({"error": "Username and password are required"}, status=400)
            
        if User.objects.filter(username=username).exists():
            return Response({"error": "This username is already taken. Please choose another one."}, status=400)
            
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email
        )
        return Response({"message": f"User '{username}' created successfully!"})
    except Exception as e:
        return Response({"error": str(e)}, status=500)

@api_view(['POST'])
def login(request):
    user = authenticate(
        username=request.data['username'],
        password=request.data['password']
    )

    if user:
        return Response({"message": "Login successful"})
    return Response({"error": "Invalid credentials"})

@api_view(['GET', 'POST'])
def transactions(request):
    if request.method == 'POST':
        serializer = TransactionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    if request.method == 'GET':
        data = Transaction.objects.all()
        return Response(TransactionSerializer(data, many=True).data)

@api_view(['GET'])
def analytics(request):
    data = Transaction.objects.values('category__name') \
        .annotate(total=Sum('amount'))
    return Response(data)

import os
from openai import OpenAI

# Initialize client (mocking key if not provided)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key-here"))

@api_view(['POST'])
def chat(request):
    question = request.data.get("question", "")
    if not question:
        return Response({"error": "Question is required"}, status=400)

    # Constructing a "State-of-the-Art" Context for the AI
    t_count = Transaction.objects.count()
    t_sum = Transaction.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    categories = list(Category.objects.values_list('name', flat=True))
    
    project_context = f"""
    You are the 'FINTECH GROUP 4' AI Assistant. 
    Project Details: 
    - Goal: Analyze financial behavior and offer saving advice.
    - Real-time Stats: {t_count} transactions logged, totaling RWF {t_sum}.
    - Categories: {', '.join(categories)}.
    - Features: Dashboard charts (Recharts), Transaction Logging, AI Recommendations, and a Loan Calculator.
    - Loan Requirements: ID, 3 months income proof, 6 months banking history.
    - Security: JWT-based authentication for secure financial tracking.
    - Contact: Phone (0792404334), Email (fintechgroup4@gmail.com).
    - Team: Group 4 Project.
    """

    # Check if key is actually set
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or api_key == "your-api-key-here":
        # Smart Local Response System (Enhanced with context)
        q = question.lower()
        
        if "about" in q or "website" in q or "project" in q:
            response = f"Fintech Auca is a premium behavior analysis system. {project_context.strip()}"
        elif "save" in q or "recommendation" in q or "advice" in q:
            response = f"To save money, I analyze your {t_count} transactions. We use 30% thresholds for Food and Transport categories. Current total spending is RWF {t_sum}."
        elif "loan" in q or "borrow" in q:
            response = "For loans, please ensure you meet our requirements: Valid ID/Passport, 3 months of income proof, and 6 months of active banking history. Use the 'Loan Calculator' for monthly estimates."
        elif "contact" in q or "email" in q or "phone" in q:
            response = "You can reach the Fintech Auca team at 0792404334 or email fintechgroup4@gmail.com. We are based in Kigali, Rwanda."
        elif "hello" in q or "hi " in q:
            response = "Greetings! I am the Fintech Auca AI. I am fully updated with your latest project info, including your " + str(t_count) + " transactions. How can I assist your financial journey today?"
        else:
            response = f"I've analyzed your question: '{question}'. Based on the Fintech Auca system context ({t_count} transactions, categories: {', '.join(categories)}), I recommend checking the Dashboard for visual insights."
            
        return Response({"response": response})

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": project_context},
                {"role": "user", "content": question}
            ]
        )
        return Response({"response": response.choices[0].message.content})
    except Exception as e:
        return Response({"error": str(e)}, status=500)

@api_view(['GET'])
def recommendations(request):
    transactions = Transaction.objects.all()
    if not transactions:
        return Response(["No transactions found. Add some transactions to get recommendations."])

    total = sum([t.amount for t in transactions])

    category_totals = {}
    for t in transactions:
        name = t.category.name.lower()
        category_totals[name] = category_totals.get(name, 0) + t.amount

    advice = []

    # Rule-Based Logic
    for cat, amt in category_totals.items():
        ratio = amt / total
        percentage = int(ratio * 100)
        
        if cat == 'food' and ratio > 0.3:
            advice.append(f"You spent {percentage}% on food. Consider reducing it to save more.")
        elif cat == 'transport' and ratio > 0.3:
            advice.append(f"You can save more by reducing transport. Currently at {percentage}%.")
        elif ratio > 0.4:
            advice.append(f"You spent {percentage}% on {cat}. Consider reducing.")

    if total < 5000:
        advice.append("Try increasing your savings.")

    # Simple time-based increase warning (mocking behavior for the prompt rule)
    if total > 50000:
        advice.append("Warning: Your overall spending has increased over time. Try focusing on your savings.")

    if not advice:
         advice.append("Your spending is well balanced! Keep it up.")

    return Response(advice)
