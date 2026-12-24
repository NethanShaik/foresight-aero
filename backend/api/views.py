from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response

from .models import Designs, ReferencesCars
from .serializers import DesignsSerializer, ReferencesCarsSerializer


# Create your views here.
@api_view(['GET'])
def health(request):
    data = {'status':"ok"}
    return Response(status=status.HTTP_200_OK, data=data)

class DesignListView(ListAPIView, RetrieveAPIView):
    queryset = Designs.objects.all().order_by('design_id')
    serializer_class = DesignsSerializer

class ReferenceCarsView(ListAPIView, RetrieveAPIView):
    queryset = ReferencesCars.objects.all().order_by('make','model','year')
    serializer_class = ReferencesCarsSerializer

class DesignDetailView(RetrieveAPIView):
    queryset = Designs.objects.all()
    serializer_class = DesignsSerializer
    lookup_field = 'design_id'