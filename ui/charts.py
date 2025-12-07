import matplotlib.pyplot as plt
from core.emotion.analyzer import EmotionalTrendAnalyzer

def plot_weekly_emotions():
    analyzer = EmotionalTrendAnalyzer()
    trends = analyzer.get_weekly_trends()
    days = [trend.date.strftime("%a") for trend in trends]
    emotions = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]
    counts = {e: [getattr(trend, f"{e}_count") for trend in trends] for e in emotions}
    plt.figure(figsize=(10,5))
    for e in emotions:
        plt.plot(days, counts[e], label=e)
    plt.legend()
    plt.title("Weekly Emotional Trends")
    plt.xlabel("Day")
    plt.ylabel("Count")
    plt.show()
