from django.urls import path, include

from dashboard.views import enquiry_views, index_views, authentication_views, user_views, wellness_views, content_views, quiz_views, product_views, archetype_views, blog_views

app_name = 'dashboard'

urlpatterns = [
    # Root-level patterns
    path('', index_views.index, name='index'),
    path('login/', index_views.admin_login, name='admin_login'),
    path("admin/login/", authentication_views.admin_login_view, name="admin-login"),
    path("logout/", authentication_views.admin_logout_view, name="admin-logout"),

    # Dashboard patterns
    path('admin/dashboard/profile/', index_views.admin_profile, name='admin_profile'),
    path('admin/dashboard/profile/edit/', index_views.admin_edit_profile, name='admin_edit_profile'),
    path('admin/dashboard/profile/password/', index_views.admin_change_password, name='admin_change_password'),
    path('admin/dashboard/forgot-password/', index_views.admin_forgot_password, name='admin_forgot_password'),  

    # Wellness Scores
    path("admin/wellness-scores/", wellness_views.wellness_score_list, name="wellness_score_list"),
    path("admin/wellness-scores/<str:user_id>/", wellness_views.wellness_report_detail, name="wellness_report_detail"),
    path("admin/wellness-scores/<str:user_id>/pdf/", wellness_views.wellness_report_pdf, name="wellness_report_pdf"),


    # Enquiries
    path("admin/enquiries/", enquiry_views.enquiry_list, name="enquiry_list"),
    path("admin/enquiries/<int:id>/", enquiry_views.enquiry_detail, name="enquiry_detail"),
    path("admin/enquiries/<int:id>/update/<str:status>/", enquiry_views.update_enquiry_status, name="enquiry_update_status"),
    
    # Users
    path("admin/users/", user_views.user_list, name="user_list"),
    path("admin/users/<str:user_id>/", user_views.user_detail, name="user_detail"),

    # Modules & Lessons
    path("admin/modules/", content_views.module_list, name="module_list"),
    path("admin/modules/<int:pk>/", content_views.module_detail, name="module_detail"), # New URL
    path("admin/modules/create/", content_views.module_create, name="module_create"),
    path("admin/modules/<int:pk>/update/", content_views.module_update, name="module_update"),
    path("admin/modules/<int:pk>/delete/", content_views.module_delete, name="module_delete"),
    path("admin/modules/<int:module_id>/lessons/create/", content_views.lesson_create, name="lesson_create"),
    path("admin/lessons/<int:pk>/update/", content_views.lesson_update, name="lesson_update"),
    path("admin/lessons/<int:pk>/delete/", content_views.lesson_delete, name="lesson_delete"),
    
    # Quizzes & Questions
    path("admin/quizzes/", quiz_views.quiz_list, name="quiz_list"),
    path("admin/quizzes/create/", quiz_views.quiz_create, name="quiz_create"),
    path("admin/quizzes/<int:pk>/", quiz_views.quiz_detail, name="quiz_detail"),
    path("admin/quizzes/<int:pk>/update/", quiz_views.quiz_update, name="quiz_update"),
    path("admin/quizzes/<int:pk>/delete/", quiz_views.quiz_delete, name="quiz_delete"),
    path("admin/quizzes/<int:quiz_id>/questions/create/", quiz_views.question_create, name="question_create"),
    path("admin/questions/<int:pk>/", quiz_views.question_detail, name="question_detail"),
    path("admin/questions/<int:pk>/update/", quiz_views.question_update, name="question_update"),
    path("admin/questions/<int:pk>/delete/", quiz_views.question_delete, name="question_delete"),
    
    # Products
    path("admin/products/", product_views.product_list, name="product_list"),
    path("admin/products/create/", product_views.product_create, name="product_create"),
    path("admin/products/<int:pk>/", product_views.product_detail, name="product_detail"),
    path("admin/products/<int:pk>/update/", product_views.product_update, name="product_update"),
    path("admin/products/<int:pk>/delete/", product_views.product_delete, name="product_delete"),

    # Archetypes
    path("admin/archetypes/", archetype_views.archetype_list, name="archetype_list"),
    path("admin/archetypes/create/", archetype_views.archetype_create, name="archetype_create"),
    path("admin/archetypes/<int:pk>/", archetype_views.archetype_detail, name="archetype_detail"),
    path("admin/archetypes/<int:pk>/update/", archetype_views.archetype_update, name="archetype_update"),
    path("admin/archetypes/<int:pk>/delete/", archetype_views.archetype_delete, name="archetype_delete"),
    
    
    # Archetype Expectations
    path("admin/archetypes/<int:archetype_id>/expectations/manage/", archetype_views.manage_expectations, name="manage_expectations"),
    path("admin/archetypes/<int:archetype_id>/expectations/create/", archetype_views.expectation_create, name="expectation_create"),
    path("admin/expectations/<int:pk>/update/", archetype_views.expectation_update, name="expectation_update"),
    path("admin/expectations/<int:pk>/delete/", archetype_views.expectation_delete, name="expectation_delete"),

    #blogs
    path('admin/blogs/', blog_views.blog_list, name='blog_list'),
    path('admin/blogs/create/', blog_views.blog_create, name='blog_create'),
    path('admin/blogs/<int:id>/edit/', blog_views.blog_edit, name='blog_edit'),
    path('admin/blogs/<int:id>/delete/', blog_views.blog_delete, name='blog_delete'),
    path('admin/blogs/<int:id>/', blog_views.blog_detail, name='blog_detail'),
]


