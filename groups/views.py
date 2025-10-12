from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json

from .models import GroupSession, GroupMember


@login_required
@require_http_methods(["POST"])
def join_group(request):
    """
    API endpoint to join an existing group using a code.

    Expected JSON body:
    {
        "code": "ABC123"
    }

    Returns:
    - Success: {"success": true, "group_id": 1, "message": "Successfully joined group"}
    - Error: {"success": false, "error": "Invalid Code"}
    """
    try:
        # Parse JSON body
        data = json.loads(request.body)
        code = data.get('code', '').strip().upper()

        # Validate code input
        if not code:
            return JsonResponse({
                'success': False,
                'error': 'Please enter a group code'
            }, status=400)

        if len(code) != 6:
            return JsonResponse({
                'success': False,
                'error': 'Group code must be 6 characters'
            }, status=400)

        # Check if group exists and is active
        try:
            group = GroupSession.objects.get(code=code, is_active=True)
        except GroupSession.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Invalid Code'
            }, status=404)

        # Check if user is already a member
        if GroupMember.objects.filter(group=group, user=request.user).exists():
            return JsonResponse({
                'success': True,
                'group_id': group.id,
                'message': 'You are already a member of this group',
                'redirect_url': f'/groups/{group.id}/'
            })

        # Add user to the group
        GroupMember.objects.create(group=group, user=request.user)

        return JsonResponse({
            'success': True,
            'group_id': group.id,
            'message': 'Successfully joined group',
            'redirect_url': f'/groups/{group.id}/'
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid request format'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': 'An error occurred. Please try again.'
        }, status=500)


@login_required
def group_lobby(request, group_id):
    """
    Display the group lobby page.
    This is where users land after successfully joining a group.
    """
    group = get_object_or_404(GroupSession, id=group_id, is_active=True)

    # Check if user is a member
    is_member = GroupMember.objects.filter(group=group, user=request.user).exists()

    if not is_member:
        messages.error(request, 'You are not a member of this group.')
        return redirect('movies:movie_list')

    members = group.members.all()

    context = {
        'group': group,
        'members': members,
        'is_creator': group.creator == request.user,
    }

    return render(request, 'groups/group_lobby.html', context)
