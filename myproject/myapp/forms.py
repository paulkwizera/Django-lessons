from django import forms

from .models import Post,Profile

class ProfileForm(forms.ModelForm):
    class Meta:
        model=Profile 
        fields=["bio","location","birth_date"]
        widgets={
            #show a calendar picker instead of a plain text box
            "birth_date":
        forms.DateInput(attrs={"type":"date"})

        }

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        #"author" is left out: the view sets it from the URL
        fields = ["title","content"]