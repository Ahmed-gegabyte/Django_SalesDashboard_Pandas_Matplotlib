import pandas as pd
import matplotlib.pyplot as plt
import os
import uuid

from django.shortcuts import render
from django.http import HttpResponse
from django.conf import settings

from .forms import UploadFileForm

def upload_file(request):
    table = None
    summary = None
    pr = None
    chart_url = None

    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded = form.save()  # Saves file to media/uploads/

            try:
                df = pd.read_csv(uploaded.file.path)
                df.columns = df.columns.str.strip().str.lower()

                if not {'category', 'quantity', 'price'}.issubset(df.columns):
                    return HttpResponse("❌ CSV must contain: Category, Quantity, and Price columns")

                # Calculations
                df['revenue'] = df['quantity'] * df['price']
                summary_df = df.groupby('category')['revenue'].sum().reset_index()
                pr_df = df[['category', 'price']].drop_duplicates()

                # HTML tables
                table = df.to_html(classes='table table-bordered', index=False)
                summary = summary_df.to_html(classes='table table-bordered table-success', index=False)
                pr = pr_df.to_html(classes='table table-bordered table-success', index=False)

                # 🔥 Chart Generation
                fig, ax = plt.subplots()
                summary_df.plot(kind='bar', x='category', y='revenue', ax=ax, legend=False)
                ax.set_ylabel("Total Revenue")
                ax.set_title("Revenue by Category")
                plt.xticks(rotation=45)
                plt.tight_layout()

                # Save to media
                filename = f"{uuid.uuid4()}.png"
                chart_path = os.path.join(settings.MEDIA_ROOT, filename)
                fig.savefig(chart_path)
                chart_url = settings.MEDIA_URL + filename

            except Exception as e:
                return HttpResponse(f"❌ Error reading CSV: {e}")
    else:
        form = UploadFileForm()

    return render(request, 'salesdata/upload.html', {
        'form': form,
        'table': table,
        'summary': summary,
        'pr': pr,
        'chart_url': chart_url
    })
