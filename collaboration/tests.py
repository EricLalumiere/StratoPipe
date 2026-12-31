""" Tests for the collaboration app. """
from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from assets.models import Asset
from projects.models import Project

from .consumers import CollaborationConsumer

User = get_user_model()


class CommentAPITests(APITestCase):
    """ Comments are attributed to the logged-in user, whatever the client sends. """
    def test_author_is_current_user(self):
        user = User.objects.create_user(username='eric', password='testpassword123')
        other = User.objects.create_user(username='other', password='testpassword123')
        project = Project.objects.create(name='P', owner=user)
        asset = Asset.objects.create(name='A', owner=user, project=project)
        self.client.force_authenticate(user=user)
        response = self.client.post(
            '/api/collaboration/comments/',
            {'asset': asset.id, 'content': 'hello', 'author': other.id},
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['author'], user.id)


class CollaborationConsumerTests(SimpleTestCase):
    """ The live channel broadcasts to logged-in users only. """
    def _communicator(self, user):
        communicator = WebsocketCommunicator(
            CollaborationConsumer.as_asgi(), '/ws/collaboration/')
        communicator.scope['user'] = user
        return communicator

    def test_anonymous_is_rejected(self):
        async def run():
            connected, _ = await self._communicator(AnonymousUser()).connect()
            self.assertFalse(connected)
        async_to_sync(run)()

    def test_message_is_broadcast(self):
        async def run():
            sender = self._communicator(User(username='a'))
            listener = self._communicator(User(username='b'))
            self.assertTrue((await sender.connect())[0])
            self.assertTrue((await listener.connect())[0])
            await sender.send_json_to({'message': 'hi'})
            self.assertEqual(await listener.receive_json_from(), {'message': 'hi'})
            await sender.disconnect()
            await listener.disconnect()
        async_to_sync(run)()
