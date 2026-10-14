import pytest
from django.conf import settings
from django.test import RequestFactory
from django.urls import reverse

from core.users.adapters import AccountAdapter, SocialAccountAdapter
from core.users.models import User

pytestmark = pytest.mark.django_db


class TestPublicSignupDisabled:
    def test_account_allow_registration_is_false(self):
        assert settings.ACCOUNT_ALLOW_REGISTRATION is False

    def test_account_adapter_is_closed(self, rf: RequestFactory):
        request = rf.get("/signup/")
        assert AccountAdapter().is_open_for_signup(request) is False

    def test_social_account_adapter_is_closed(self, rf: RequestFactory):
        request = rf.get("/signup/")
        assert SocialAccountAdapter().is_open_for_signup(request, None) is False

    def test_get_signup_redirects_to_login(self, client):
        response = client.get("/pt-br/signup/")
        assert response.status_code == 302
        assert response.url == reverse("account_login")
        assert b'id="signup_form"' not in response.content
        assert b"account_signup" not in response.content

    def test_get_signup_without_language_prefix_does_not_show_form(self, client):
        response = client.get("/signup/", follow=True)
        assert response.status_code == 200
        assert b'id="signup_form"' not in response.content
        login_url = reverse("account_login")
        redirected_urls = [url for url, _status in response.redirect_chain]
        assert any(login_url in url for url in redirected_urls)

    def test_post_signup_does_not_create_user(self, client):
        user_count = User.objects.count()
        response = client.post(
            "/pt-br/signup/",
            data={
                "username": "publicsignup",
                "email": "publicsignup@example.com",
                "password1": "My_R@ndom-P@ssw0rd",
                "password2": "My_R@ndom-P@ssw0rd",
            },
        )
        assert response.status_code == 302
        assert response.url == reverse("account_login")
        assert User.objects.count() == user_count
        assert not User.objects.filter(username="publicsignup").exists()

    def test_login_page_has_no_signup_link(self, client):
        response = client.get(reverse("account_login"))
        assert response.status_code == 200
        content = response.content.decode()
        assert "signup_form" not in content
        assert reverse("account_signup") not in content
