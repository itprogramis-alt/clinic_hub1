from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class ScheduleDoctor(models.Model):
    doctor = models.ForeignKey(
        'Doctor',
        on_delete=models.CASCADE,
        related_name='doctor_schedules',
    )
    weekday = models.ForeignKey(
        'clinic_app.WeekDay',
        on_delete=models.CASCADE,
        verbose_name='День недели',
    )
    open_time = models.TimeField(verbose_name='Выход на работу')
    close_time = models.TimeField(verbose_name='Уход с работы')
    is_working = models.BooleanField(default=True, verbose_name='Рабочий день')

    class Meta:
        verbose_name = 'График работы'
        verbose_name_plural = 'Графики работы'
        unique_together = ('doctor', 'weekday')
        ordering = ['weekday__order']

    def __str__(self):
        return f"{self.doctor.first_name} {self.doctor.last_name} — {self.weekday.name}"


class Specialization(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название специализации')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='URL-имя')
    description = models.TextField(verbose_name='Описание специализации')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    def __str__(self):
        return self.name


class Doctor(models.Model):
    user = models.OneToOneField(
        'users_app.User',
        on_delete=models.CASCADE,
        related_name='doctor_profile',
        verbose_name='Пользователь',
        null=True,
        blank=True,
    )
    clinics = models.ManyToManyField(
        'clinic_app.Clinic',
        related_name='doctors',
        blank=True,
    )
    first_name = models.CharField(max_length=25, verbose_name='Имя')
    last_name = models.CharField(max_length=25, verbose_name='Фамилия')
    specialization = models.ForeignKey(
        Specialization,
        on_delete=models.CASCADE,
        related_name='doctors',
        verbose_name='Специализация',
    )
    contact_phone = models.CharField(
        max_length=20,
        verbose_name='Контактный телефон',
        null=True,
        blank=True,
    )
    bio = models.TextField(max_length=1000, verbose_name='Биография')
    photo = models.ImageField(
        upload_to='doctors/',
        verbose_name='Фото',
        null=True,
        blank=True,
    )
    serviced_patients_number = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Количество обслуженных пациентов',
    )
    experience = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Опыт работы (лет)',
    )
    education = models.TextField(verbose_name='Образование')
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=0.0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        verbose_name='Рейтинг',
    )
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['updated_at']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def update_rating(self):
        approved_reviews = self.reviews.filter(moderation_status='approved')
        if approved_reviews.exists():
            avg_rating = approved_reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg_rating, 1)
        else:
            self.rating = 0.0
        self.save(update_fields=['rating'])


class ReviewDoctor(models.Model):
    RATING_CHOICES = [
        (1, '1 - Плохо'),
        (2, '2 - Удовлетворительно'),
        (3, '3 - Нормально'),
        (4, '4 - Хорошо'),
        (5, '5 - Отлично'),
    ]

    MODERATION_STATUS = [
        ('pending', 'На модерации'),
        ('approved', 'Одобрен'),
        ('rejected', 'Отклонен'),
    ]

    user = models.ForeignKey(
        'users_app.User',
        on_delete=models.CASCADE,
        related_name='doctor_reviews',
        verbose_name='Пользователь',
    )
    doctor = models.ForeignKey(
        'Doctor',
        on_delete=models.CASCADE,
        related_name='reviews',
    )
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        verbose_name='Оценка',
    )
    text = models.TextField(max_length=1000, verbose_name='Текст отзыва')
    moderation_status = models.CharField(
        max_length=10,
        choices=MODERATION_STATUS,
        default='pending',
        verbose_name='Статус модерации',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        unique_together = ('user', 'doctor')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['updated_at']),
        ]

    def __str__(self):
        return f"Отзыв от {self.user.email} для {self.doctor.first_name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.doctor.update_rating()