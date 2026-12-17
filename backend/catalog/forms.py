from django import forms

from .models import Category, Venue


class EventFilterForm(forms.Form):
    q = forms.CharField(
        label="Поиск",
        required=False,
        max_length=200,
    )
    category = forms.ModelChoiceField(
        label="Категория",
        queryset=Category.objects.all(),
        required=False,
        empty_label="Все категории",
    )
    venue = forms.ModelChoiceField(
        label="Площадка",
        queryset=Venue.objects.all(),
        required=False,
        empty_label="Все площадки",
    )
    date = forms.DateField(
        label="Дата мероприятия",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    sort = forms.ChoiceField(
        label="Сортировка",
        required=False,
        choices=[
            ("date", "Ближайшие мероприятия"),
            ("name", "По названию"),
            ("new", "Сначала новые"),
        ],
    )