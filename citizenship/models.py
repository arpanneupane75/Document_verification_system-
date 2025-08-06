from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.contrib.auth.models import User


class ValidationResult(models.Model):
    """Model to store validation results."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='validation_results',
    )
    blur_score = models.FloatField()
    blur_status = models.CharField(max_length=10, default="Unknown")
    brightness_score = models.FloatField()
    brightness_status = models.CharField(max_length=10, default="Unknown")
    distance_score = models.FloatField()
    distance_status = models.CharField(max_length=10, default="Unknown")
    liveness_status = models.CharField(max_length=10, default="Unknown")
    trust_score = models.FloatField()
    overall_status = models.CharField(max_length=10, default="Unknown")
    created_at = models.DateTimeField(auto_now_add=True)
    face_recognition_passed = models.BooleanField(default=False)
    similarity_score = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"Validation Result {self.id} for {self.user.username}"

def upload_to(instance, filename):
  return 'citizenship_documents/{}/{}.jpg'.format(instance.user.id, filename)


class CitizenshipDetail(models.Model):
    """Model for storing citizenship details."""
    number = models.CharField(max_length=255, verbose_name="नागरिकता नं.")
    name1 = models.CharField(max_length=255, verbose_name="नाम/थर")
    gender = models.CharField(max_length=255, verbose_name="लिङ्ग")
    place1 = models.CharField(max_length=255, verbose_name="जन्मस्थान")
    permanent1 = models.CharField(max_length=255, verbose_name="स्थायी ठेगाना")
    birth1 = models.DateField(verbose_name="जन्म मिति (वि.सं.)")
    father = models.CharField(max_length=255, verbose_name="बुबाको नाम")
    cititype1 = models.CharField(max_length=255, verbose_name="ना. कि.")
    fatheradd = models.CharField(max_length=255, verbose_name="ठेगाना (Father's)")
    mother = models.CharField(max_length=255, verbose_name="आमाको नाम")
    cititype2 = models.CharField(max_length=255, verbose_name="ना.कि. (Mother's)")
    motheradd = models.CharField(max_length=255, verbose_name="ठेगाना (Mother's)")
    name2 = models.CharField(max_length=255, verbose_name="Name")
    birth2 = models.DateField(verbose_name="DateofBirth")
    place2 = models.CharField(max_length=255, verbose_name="Birthplace")
    permanent2 = models.CharField(max_length=255, verbose_name="PermanentAddress")
    issue = models.DateField(verbose_name="जारी मिति")

    def __str__(self):
        return f"{self.name1} - {self.number}"  # Customizable string representation

class VerificationScore(models.Model):
    """Model to store the verification score for users."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='verification_score')
    total_score = models.IntegerField(default=0)

    def __str__(self):
        return f"Verification score for {self.user.username}: {self.total_score}"