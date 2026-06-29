from django import forms
# pyrefly: ignore [missing-import]
from .models import StudentProfile, Resource, StudyGroup, GroupResource 

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['college', 'semester', 'courses', 'strengths', 'study_time', 'availability', 'bio', 'profile_pic']
        widgets = {
            'college': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. CDGI Indore'}),
            'semester': forms.NumberInput(attrs={'class': 'form-input'}),
            'courses': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python, Math, DBMS'}),
            'strengths': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python expert'}),
            'study_time': forms.Select(attrs={'class': 'form-input'}),
            'availability': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Monday, Wednesday'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Apne baare mein kuch likho...', 'rows': 3}),
            'profile_pic': forms.FileInput(attrs={'class': 'form-input'}),
        }

class ResourceForm(forms.Form):
    title = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python Notes Chapter 1'}))
    description = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Optional...', 'rows': 3}))
    subject = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python, Math'}))
    file = forms.FileField(widget=forms.FileInput(attrs={'class': 'form-input'}))

class BuddySearchForm(forms.Form):
    course = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Search by course'}))
    semester = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Semester'}))
    study_time = forms.ChoiceField(required=False, choices=[('', 'Any'), ('morning', 'Morning'), ('night', 'Night'), ('anytime', 'Anytime')], widget=forms.Select(attrs={'class': 'form-input'}))

class StudyGroupForm(forms.ModelForm):
    class Meta:
        model = StudyGroup
        fields = ['name', 'subject', 'description', 'rules', 'group_type']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python Learners, DBMS Group'}),
            'subject': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python, Math, DBMS'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Is group ke baare mein batao...', 'rows': 3}),
            'rules': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Group rules likhо (optional)...', 'rows': 3}),
            'group_type': forms.Select(attrs={'class': 'form-input'}),
        }

class GroupResourceForm(forms.ModelForm):
    class Meta:
        model = GroupResource
        fields = ['title', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Resource ka naam'}),
            'file': forms.FileInput(attrs={'class': 'form-input'}),
        }
ALLOWED_EXTENSIONS = ['pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx', 'txt', 'jpg', 'jpeg', 'png', 'gif', 'webp']
ALLOWED_MIMETYPES = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'text/plain',
    'image/jpeg', 'image/png', 'image/gif', 'image/webp',
]
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

class ResourceForm(forms.Form):
    title = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python Notes Chapter 1'}))
    description = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Optional description...', 'rows': 3}))
    subject = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Python, Math'}))
    file = forms.FileField(widget=forms.FileInput(attrs={'class': 'form-input', 'accept': '.pdf,.doc,.docx,.ppt,.pptx,.xls,.xlsx,.txt,.jpg,.jpeg,.png,.gif,.webp'}))

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Extension check
            ext = file.name.split('.')[-1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                raise forms.ValidationError(f'File type ".{ext}" not allowed! Allowed: {", ".join(ALLOWED_EXTENSIONS)}')
            # Size check
            if file.size > MAX_FILE_SIZE:
                raise forms.ValidationError(f'File too large! Max size is 10MB. Your file: {round(file.size/(1024*1024),2)}MB')
            # MIME type check
            import magic
            try:
                mime = magic.from_buffer(file.read(2048), mime=True)
                file.seek(0)
                if mime not in ALLOWED_MIMETYPES:
                    raise forms.ValidationError(f'File content not allowed! Detected type: {mime}')
            except:
                file.seek(0)
        return file