from django.core.management import call_command
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import ContactForm


def _ensure_contact_table() -> None:
    """Ensure the SQLite table exists when running in ephemeral environments like Vercel."""
    if "portfolio_contactmessage" not in connection.introspection.table_names():
        call_command("migrate", verbosity=0, interactive=False)


def _is_ajax(request) -> bool:
    return (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or "application/json" in request.headers.get("Accept", "")
    )


def _portfolio_context(form: ContactForm, submitted: bool = False) -> dict:
    return {
        "form": form,
        "submitted": submitted,
        "owner": {
            "name": "ALMORADZMI S. SAMUDDIN",
            "short_name": "Samuddin",
            "headline": "Dedicated Student, Creative Thinker & Aspiring Web Developer",
            "email": "almoradzmisamuddin734@gmail.com",
            "phone": "09460254093",
        },
        "activities": [
            {
                "id": "basketball",
                "title": "Basketball",
                "category": "Sports & Teamwork",
                "image": "images/basketball.svg",
                "alt": "Minimalist editorial illustration of a basketball on a court",
                "description": (
                    "I enjoy playing basketball because it is fun, keeps me active, "
                    "and gives me a chance to improve my teamwork and skills."
                ),
                "highlights": ["Teamwork", "Agility", "Focus"],
            },
            {
                "id": "badminton",
                "title": "Badminton",
                "category": "Focus & Coordination",
                "image": "images/badminton.svg",
                "alt": "Minimalist editorial illustration of a badminton racket and shuttlecock",
                "description": (
                    "Playing badminton is one of my favorite activities. It helps me "
                    "stay active, enjoy friendly games, and practice focus and coordination."
                ),
                "highlights": ["Precision", "Reflexes", "Endurance"],
            },
            {
                "id": "volleyball",
                "title": "Volleyball",
                "category": "Energy & Collaboration",
                "image": "images/volleyball.svg",
                "alt": "Minimalist editorial illustration of a volleyball against court lines",
                "description": (
                    "I enjoy playing volleyball because it keeps me active, builds "
                    "teamwork, and helps me improve my coordination and skills."
                ),
                "highlights": ["Communication", "Coordination", "Team Spirit"],
            },
            {
                "id": "ui-design",
                "title": "UI & Visual Design",
                "category": "Creative Exploration",
                "image": "images/design_studio.svg",
                "alt": "Minimalist editorial illustration of a UI design workspace",
                "description": (
                    "Exploring clean layouts, typography, and visual storytelling "
                    "using Figma, Photoshop, and video editing tools."
                ),
                "highlights": ["Figma", "Photoshop", "Video Editing"],
            },
            {
                "id": "web-dev",
                "title": "Web Development",
                "category": "Building & Learning",
                "image": "images/web_dev.svg",
                "alt": "Minimalist editorial illustration of a modern web development setup",
                "description": (
                    "Crafting responsive, structured web experiences with Django, "
                    "HTML, CSS, and vanilla JavaScript."
                ),
                "highlights": ["Django", "JavaScript", "HTML & CSS"],
            },
        ],
    }


@require_http_methods(["GET", "POST"])
def home(request):
    """Render the main portfolio page and handle standard form submissions."""
    if request.method == "POST":
        _ensure_contact_table()
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            if _is_ajax(request):
                return JsonResponse(
                    {
                        "success": True,
                        "message": "Thank you for reaching out! Your message has been sent.",
                    }
                )
            return redirect("/?sent=1#contact")
        if _is_ajax(request):
            return JsonResponse(
                {
                    "success": False,
                    "errors": {
                        field: [str(err) for err in errs]
                        for field, errs in form.errors.items()
                    },
                },
                status=400,
            )
        return render(
            request,
            "portfolio/index.html",
            _portfolio_context(form, submitted=False),
            status=400,
        )

    submitted = request.GET.get("sent") == "1"
    form = ContactForm()
    return render(
        request,
        "portfolio/index.html",
        _portfolio_context(form, submitted=submitted),
    )


@require_http_methods(["POST"])
def contact_submit(request):
    """Dedicated endpoint for AJAX contact form submissions."""
    _ensure_contact_table()
    form = ContactForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse(
            {
                "success": True,
                "message": "Thank you! Your message has been received and saved.",
            }
        )
    return JsonResponse(
        {
            "success": False,
            "errors": {
                field: [str(err) for err in errs]
                for field, errs in form.errors.items()
            },
        },
        status=400,
    )
