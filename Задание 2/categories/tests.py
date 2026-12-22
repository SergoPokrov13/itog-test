from django.contrib import admin
from django.test import Client, TestCase
from django.urls import reverse
from .models import Category


class CategoryTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Новости", description="Описание")
        self.pk = self.category.pk

    def test_model_and_admin(self):
        self.assertEqual(str(self.category), "Новости")
        self.assertEqual(Category._meta.get_field("name").max_length, 100)
        self.assertTrue(Category._meta.get_field("name").unique)
        self.assertTrue(Category._meta.get_field("description").blank)
        self.assertTrue(admin.site.is_registered(Category))

    def test_list(self):
        response = self.client.get(reverse("category_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "categories/category_list.html")
        self.assertIn(self.category, response.context["categories"])
        self.assertContains(response, reverse("category_detail", args=[self.pk]))
        self.assertContains(response, "Описание")

    def test_empty_list(self):
        Category.objects.all().delete()
        response = self.client.get(reverse("category_list"))
        self.assertContains(response, "Категорий пока нет.")

    def test_detail_and_404(self):
        response = self.client.get(reverse("category_detail", args=[self.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "categories/category_detail.html")
        self.assertEqual(response.context["category"], self.category)
        self.assertContains(response, "Новости")
        for route in ["category_detail", "category_edit", "category_delete"]:
            self.assertEqual(self.client.get(reverse(route, args=[9999])).status_code, 404)

    def test_create_get(self):
        response = self.client.get(reverse("category_create"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "categories/category_form.html")
        self.assertFalse(response.context["form"].is_bound)

    def test_create_post(self):
        response = self.client.post(
            reverse("category_create"), {"name": "Книги", "description": "Описание книг"}
        )
        category = Category.objects.get(name="Книги")
        self.assertEqual(category.description, "Описание книг")
        self.assertRedirects(response, reverse("category_detail", args=[category.pk]))

    def test_create_without_description(self):
        response = self.client.post(reverse("category_create"), {"name": "Игры"})
        category = Category.objects.get(name="Игры")
        self.assertEqual(category.description, "")
        self.assertRedirects(response, reverse("category_detail", args=[category.pk]))

    def test_invalid_create(self):
        for name in ["", "Новости", "a" * 101]:
            with self.subTest(name=name):
                response = self.client.post(reverse("category_create"), {"name": name})
                self.assertEqual(response.status_code, 200)
                self.assertIn("name", response.context["form"].errors)
        self.assertEqual(Category.objects.count(), 1)

    def test_edit_get(self):
        response = self.client.get(reverse("category_edit", args=[self.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "categories/category_form.html")
        self.assertEqual(response.context["form"].initial["name"], "Новости")

    def test_edit_post(self):
        response = self.client.post(
            reverse("category_edit", args=[self.pk]), {"name": "Новое"}
        )
        self.assertRedirects(response, reverse("category_detail", args=[self.pk]))
        self.category.refresh_from_db()
        self.assertEqual(self.category.name, "Новое")

    def test_edit_invalid(self):
        Category.objects.create(name="Занято")
        response = self.client.post(
            reverse("category_edit", args=[self.pk]), {"name": "Занято"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("name", response.context["form"].errors)
        self.category.refresh_from_db()
        self.assertEqual(self.category.name, "Новости")

    def test_delete_get(self):
        response = self.client.get(reverse("category_delete", args=[self.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "categories/category_confirm_delete.html")
        self.assertTrue(Category.objects.filter(pk=self.pk).exists())

    def test_delete_post(self):
        response = self.client.post(reverse("category_delete", args=[self.pk]))
        self.assertRedirects(response, reverse("category_list"))
        self.assertFalse(Category.objects.filter(pk=self.pk).exists())

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        for route, args in [
            ("category_create", []),
            ("category_edit", [self.pk]),
            ("category_delete", [self.pk]),
        ]:
            url = reverse(route, args=args)
            self.assertContains(client.get(url), 'csrfmiddlewaretoken')
            self.assertEqual(client.post(url, {"name": "Test"}).status_code, 403)
