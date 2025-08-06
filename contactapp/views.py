from django.shortcuts import render, redirect, get_object_or_404
from .models import Contact
from .forms import ContactForm
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from django.contrib.auth import login,logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
import csv
import io
from django.http import HttpResponse
from .forms import CSVImportForm
from xhtml2pdf import pisa
from django.template.loader import render_to_string

# Create your views here.

def register_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save()
            login(request,user)
            messages.success(request, 'Registration successful')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'contactapp/register.html', {'form': form})

def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request,form.get_user())
            messages.success(request, 'Login successful')
            return redirect('contact_list')
    else:
        form = AuthenticationForm()
    return render(request, 'contactapp/login.html', {'form': form})

def logout_user(request):
    logout(request)
    messages.success(request, 'Logged out.')
    return redirect('login')

@login_required(login_url='login')
def export_contacts_csv(request):
    contacts = Contact.objects.filter(user=request.user)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="contacts.csv"'
    writer = csv.writer(response)
    writer.writerow(['First Name', 'Last Name', 'Phone Number', 'Message'])
    for contact in contacts:
        writer.writerow([contact.first_name, contact.last_name,contact.phone_number,contact.message])
    return response

@login_required(login_url='login')
def import_contacts_csv(request):
    if request.method == 'POST':
        csv_file = request.FILES.get('csv_file')

        if not csv_file:
            messages.error(request, "No file uploaded.")
            return redirect('import_contacts')

        if not csv_file.name.endswith('.csv'):
            messages.error(request, "Please upload a valid .csv file.")
            return redirect('import_contacts')

        try:
            decoded_file = csv_file.read().decode('utf-8')
        except UnicodeDecodeError:
            messages.error(request, "File encoding must be UTF-8.")
            return redirect('import_contacts')

        io_string = io.StringIO(decoded_file)
        reader = csv.reader(io_string)
        imported_count = 0
        for row in reader:
                if len(row) >= 4:
                    first_name, last_name, phone_number,message = row[0], row[1], row[2],row[3]
                    Contact.objects.create(
                        user=request.user,
                        first_name=first_name,
                        last_name=last_name,
                        phone_number=phone_number,
                        message=message
                    )
                    imported_count += 1

        if imported_count > 0:
            messages.success(request, f"{imported_count} contacts imported successfully!")
        else:
            messages.warning(request, "No contacts imported. Please check the CSV content.")

        return redirect('contact_list')
    else:
        form = CSVImportForm()
    return render(request, 'contactapp/import_contacts.html', {'form': form})


@login_required(login_url='login')
def export_contacts_pdf(request):
    contacts = Contact.objects.filter(user=request.user)
    html = render_to_string('contactapp/contacts_pdf.html', {'contacts': contacts})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="contacts.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse("Error generating PDF", status=500)
    return response


@login_required(login_url='login')
def contact_list(request):
    query = request.GET.get('q')
    contacts = Contact.objects.filter(user=request.user)
    if query:
        contacts = contacts.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone_number__icontains=query)
        )
    return render(request, 'contactapp/contact_list.html', {'contacts': contacts, 'query': query})
@login_required(login_url='login')
def add_contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact=form.save(commit=False)
            contact.user=request.user
            contact.save()
            messages.success(request, "Contact added successfully!")
            return redirect('contact_list')
    else:
        form = ContactForm()
    return render(request, 'contactapp/add_contact.html', {'form': form})

@login_required(login_url='login')
def edit_contact(request,pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == 'POST':
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, "Contact added successfully!")
            return redirect('contact_list')
    else:
        form = ContactForm(instance=contact)
    return render(request, 'contactapp/edit_contact.html', {'form': form})


@login_required(login_url='login')
def delete_contact(request,pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == 'POST':
        contact.delete()
        messages.success(request, "Contact deleted!")
        return redirect('contact_list')
    return render(request, 'contactapp/delete_contact.html', {'contact': contact})

