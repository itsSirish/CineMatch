from django.db import models
from django.contrib.auth.models import User
import string
import random


class GroupSession(models.Model):
    """
    Represents a group session for collaborative movie matching.
    Each session has a unique 6-character code that users can use to join.
    """
    code = models.CharField(max_length=6, unique=True, db_index=True)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Group {self.code} (Created by {self.creator.username})"

    @staticmethod
    def generate_unique_code():
        """Generate a unique 6-character alphanumeric code"""
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not GroupSession.objects.filter(code=code).exists():
                return code


class GroupMember(models.Model):
    """
    Represents a user's membership in a group session.
    Tracks when users join groups.
    """
    group = models.ForeignKey(GroupSession, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='group_memberships')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['joined_at']
        unique_together = ['group', 'user']  # A user can only join a group once

    def __str__(self):
        return f"{self.user.username} in Group {self.group.code}"
