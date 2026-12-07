from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='categories/', blank=True, null=True)

    def __str__(self):
        return self.name


class Service(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration = models.PositiveIntegerField(help_text="Продолжительность в минутах")

    def __str__(self):
        return self.name


class Schedule(models.Model):
    work_days = models.CharField(max_length=100)  # пример: "Mon-Fri"
    rest_days = models.CharField(max_length=100)  # пример: "Sat-Sun"
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_working = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.work_days} {self.start_time}-{self.end_time}"


class WeekDay(models.Model):
    name = models.CharField(max_length=20)
    order = models.PositiveSmallIntegerField(unique=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


class Clinic(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='clinics/', blank=True, null=True)
    logo = models.ImageField(upload_to='clinics/', blank=True, null=True)
    contact = models.CharField(max_length=100)
    email = models.EmailField()

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='clinics',
    )
    services = models.ManyToManyField(Service, related_name='clinics', blank=True)
    schedule = models.OneToOneField(
        Schedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class HeroBanner(models.Model):
    title = models.CharField(
        max_length=120,
        default='Главное фото портала',
        verbose_name='Подпись / заголовок',
    )
    image = models.ImageField(
        upload_to='hero/',
        verbose_name='Большое фото на главной',
        blank=True,
        null=True,
    )
    is_active = models.BooleanField(default=True, verbose_name='Показывать на главной')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    class Meta:
        verbose_name = 'Главное фото'
        verbose_name_plural = 'Главное фото'

    def __str__(self):
        return self.title                