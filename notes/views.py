from django.shortcuts import render, redirect
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Note, Category, Tag
from .forms import RegisterForm,NoteForm, CategoryForm, TagForm


from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

import bleach

ALLOWED_TAGS = ['b','i','u','strong','em','p','ul','ol','li']



@login_required
@csrf_exempt
def quick_save_note(request, pk):
    if request.method == "POST":
        note = get_object_or_404(Note, pk=pk, owner=request.user)
        data = json.loads(request.body)
        note.content = data.get('content', note.content)
        note.save()
        return JsonResponse({'status': 'Saved'})

def note_pdf(request, pk):
    note = Note.objects.get(pk=pk)

    template = get_template("notes/note_pdf.html")
    html = template.render({"note": note})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="note_{note.id}.pdf"'

    pisa.CreatePDF(html, dest=response)

    return response

def register(request):
    if request.user.is_authenticated:
        return redirect('notes:note_list')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # log user in immediately after registration
            return redirect('notes:note_list')
    else:
        form = UserCreationForm()
    
    return render(request, 'notes/register.html', {'form': form})

@login_required
def note_list(request):

    # Base queryset
    notes_qs = (
        Note.objects
        .filter(owner=request.user)
        .select_related('category')
        .prefetch_related('tags')
        .order_by('-id')
    )

    # Category filter
    category_id = request.GET.get('category')
    category_id = int(category_id) if category_id else None
    if category_id:
        notes_qs = notes_qs.filter(category_id=category_id)

    # Tag filter
    tag_id = request.GET.get('tag')
    tag_id = int(tag_id) if tag_id else None
    if tag_id:
        notes_qs = notes_qs.filter(tags__id=tag_id)

    # Pagination
    paginator = Paginator(notes_qs, 6)  # 6 notes per page
    page_number = request.GET.get('page')
    notes = paginator.get_page(page_number)

    # ALLOWED TAGS for preview
    ALLOWED_TAGS = ['b','i','u','strong','em','p','ul','ol','li']

    # Prepare safe preview for each note
    for note in notes:
        clean_html = bleach.clean(note.content, tags=ALLOWED_TAGS, strip=True)
        note.preview = ' '.join(clean_html.split()[:20]) + '...'

    # Data for filters
    categories = Category.objects.filter(user=request.user)
    tags = Tag.objects.filter(user=request.user)

    # Dashboard stats
    total_notes = Note.objects.filter(owner=request.user).count()
    total_categories = categories.count()
    total_tags = tags.count()

    context = {
        "notes": notes,
        "categories": categories,
        "tags": tags,
        "selected_category": category_id,
        "selected_tag": tag_id,
        "total_notes": total_notes,
        "total_categories": total_categories,
        "total_tags": total_tags,
    }

    return render(request, "notes/note_list.html", context)


@login_required
def note_create(request):

    if request.method == 'POST':
        form = NoteForm(request.POST)

        if form.is_valid():
            note = form.save(commit=False)
            note.owner = request.user
            note.save()
            form.save_m2m()

            return redirect('notes:note_list')

    else:
        form = NoteForm()

    return render(request, 'notes/note_form.html', {'form': form})

@login_required
def note_update(request, pk):

    note = get_object_or_404(Note, pk=pk, owner=request.user)

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)

        if form.is_valid():
            form.save()
            return redirect('notes:note_list')

    else:
        form = NoteForm(instance=note)

    return render(request, 'notes/note_form.html', {'form': form})

@login_required
def note_delete(request, pk):

    note = get_object_or_404(Note, pk=pk, owner=request.user)

    if request.method == 'POST':
        note.delete()
        return redirect('notes:note_list')

    return render(request, 'notes/note_confirm_delete.html', {'note': note})

from django.shortcuts import render, get_object_or_404
from .models import Note

def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk)
    return render(request, 'notes/note_detail.html', {'note': note})

@login_required
def category_list(request):

    categories = Category.objects.filter(user=request.user)

    return render(request, 'notes/category_list.html', {'categories': categories})

@login_required
def category_create(request):

    if request.method == 'POST':
        form = CategoryForm(request.POST)

        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()

            return redirect('notes:category_list')

    else:
        form = CategoryForm()

    return render(request, 'notes/category_form.html', {'form': form})

@login_required
def tag_list(request):

    tags = Tag.objects.filter(user=request.user)

    return render(request, 'notes/tag_list.html', {'tags': tags})

@login_required
def tag_create(request):

    if request.method == 'POST':
        form = TagForm(request.POST)

        if form.is_valid():
            tag = form.save(commit=False)
            tag.user = request.user
            tag.save()

            return redirect('notes:tag_list')

    else:
        form = TagForm()

    return render(request, 'notes/tag_form.html', {'form': form})

@login_required
def category_update(request, pk):

    category = get_object_or_404(Category, pk=pk, user=request.user)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)

        if form.is_valid():
            form.save()
            return redirect('notes:category_list')

    else:
        form = CategoryForm(instance=category)

    return render(request, 'notes/category_form.html', {'form': form})

@login_required
def category_delete(request, pk):

    category = get_object_or_404(Category, pk=pk, user=request.user)

    if request.method == 'POST':
        category.delete()
        return redirect('notes:category_list')

    return render(request, 'notes/category_confirm_delete.html', {'category': category})

@login_required
def tag_update(request, pk):

    tag = get_object_or_404(Tag, pk=pk, user=request.user)

    if request.method == 'POST':
        form = TagForm(request.POST, instance=tag)

        if form.is_valid():
            form.save()
            return redirect('notes:tag_list')

    else:
        form = TagForm(instance=tag)

    return render(request, 'notes/tag_form.html', {'form': form})


@login_required
def tag_delete(request, pk):

    tag = get_object_or_404(Tag, pk=pk, user=request.user)

    if request.method == 'POST':
        tag.delete()
        return redirect('notes:tag_list')

    return render(request, 'notes/tag_confirm_delete.html', {'tag': tag})



