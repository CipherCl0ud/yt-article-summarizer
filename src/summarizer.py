import re
from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)
from transformers import pipeline
from newspaper import Article


# ------------- URL DETECTION -------------

def is_youtube_url(text: str) -> bool:
    return "youtube.com/watch" in text or "youtu.be/" in text


def is_url(text: str) -> bool:
    return text.startswith("http://") or text.startswith("https://")


def extract_video_id(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower() if parsed.hostname else ""

    if "youtube.com" in host:
        # https://www.youtube.com/watch?v=VIDEO_ID
        query = parse_qs(parsed.query)
        return query.get("v", [""])[0]

    if "youtu.be" in host:
        # https://youtu.be/VIDEO_ID
        return parsed.path.lstrip("/")

    return ""


# ------------- TEXT FETCHING -------------

def get_youtube_transcript(url: str, language: str = "en") -> str:
    """
    Fetch transcript text from a YouTube video using YouTubeTranscriptApi.get_transcript.
    This matches the 1.2.x API (languages must be a list).
    """
    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError("Invalid YouTube URL. Could not extract video ID.")

    try:
        segments = YouTubeTranscriptApi.get_transcript(video_id, languages=[language])
    except TranscriptsDisabled:
        raise RuntimeError("Transcript is disabled for this video.")
    except NoTranscriptFound:
        raise RuntimeError("Transcript not found for this video/language.")
    except VideoUnavailable:
        raise RuntimeError("Video is unavailable or private.")
    except Exception as e:
        raise RuntimeError(f"Failed to fetch transcript: {e}")

    text = " ".join(seg.get("text", "") for seg in segments if seg.get("text"))
    return clean_whitespace(text)


def get_article_text(url: str) -> str:
    article = Article(url)
    article.download()
    article.parse()
    return clean_whitespace(article.text)


def clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


# ------------- SUMMARIZATION -------------

_summarizer = None


def get_summarizer():
    global _summarizer
    if _summarizer is None:
        _summarizer = pipeline(
            "summarization",
            model="Falconsai/text_summarization",
        )
    return _summarizer


def summarize_text(text: str, max_chars: int = 4000) -> str:
    text = clean_whitespace(text)
    if not text:
        raise ValueError("No text to summarize.")
    if len(text) > max_chars:
        text = text[:max_chars]

    summarizer = get_summarizer()
    result = summarizer(
        text,
        max_length=180,
        min_length=60,
        do_sample=False,
    )
    return result[0]["summary_text"].strip()


# ------------- MAIN ENTRY FUNCTION -------------

def summarize_input(user_input: str) -> tuple[str, str]:
    user_input = user_input.strip()
    if not user_input:
        raise ValueError("Input is empty.")

    if is_youtube_url(user_input):
        full_text = get_youtube_transcript(user_input)
        summary = summarize_text(full_text)
        return "youtube", summary

    if is_url(user_input):
        full_text = get_article_text(user_input)
        summary = summarize_text(full_text)
        return "article", summary

    summary = summarize_text(user_input)
    return "text", summary


# ------------- CLI TEST -------------

if __name__ == "__main__":
    inp = input("Enter YouTube URL, article URL, or text: ").strip()
    src_type, summary = summarize_input(inp)
    print(f"\n[Source: {src_type}]\n")
    print(summary)
