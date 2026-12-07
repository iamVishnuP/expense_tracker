from django.shortcuts import render,get_object_or_404

from rest_framework.views import APIView
from rest_framework import authentication 
from rest_framework  import  permissions
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser,FormParser
from rest_framework import status

from transactions.services import scan_bill
from transactions.serializers import ExpenseSerializer
from transactions.models import Expense
from transactions.permissions import IsOwner

from django.db.models import Sum

from datetime import datetime





# Create your views here.

class ExpenseListCreateView(APIView):

    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def get(self,request):

        auth_user= request.user

        qs= Expense.objects.filter(owner=auth_user)
        serializer_instance= ExpenseSerializer(qs,many=True)
        return Response(serializer_instance.data)

    def post(self,request):

        form_data=request.data
        auth_user=request.user

        serializer_instance=ExpenseSerializer(data=form_data)
        if serializer_instance.is_valid():
            serializer_instance.save(owner=auth_user)
            return Response(serializer_instance.data)
        else:
            return Response(serializer_instance.errors)

class ExpenseRetreieveUpdateDeleteView(APIView):
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsOwner]

    def get(self,request,pk=None):
        qs=get_object_or_404(Expense,id=pk)

        self.check_object_permissions(request,qs)

        serializer_instance=ExpenseSerializer(qs)
        return Response(serializer_instance.data)

    def put(self,request,pk=None):

        instance=get_object_or_404(Expense,id=pk)
        form_data=request.data

        self.check_object_permissions(request,instance)

        serializer_instance=ExpenseSerializer(data=form_data, instance=instance)

        if serializer_instance.is_valid():
            serializer_instance.save()
            return Response(serializer_instance.data)
        else:
            return Response(serializer_instance.error)

    def delete(self,request,pk=None):
        instance=get_object_or_404(Expense,id=pk)

        self.check_object_permissions(request,instance)

        instance.delete()
        return Response({"message":"deleted"})


class ExpenseSummaryView(APIView):

    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def get(self,request):

        auth_user_expense=Expense.objects.filter(owner=request.user)
        response_data={
            "todays_total":0,
            "monthly_total":0,
            "monthly_summary":0,
            "todays_summary":0
           
        }
       #to get curr date
        curr_date=datetime.today().date()

        #to get curr month and year
        curr_month=datetime.today().month
        curr_year=datetime.today().year

        # to get monthly expenses
        monthly_total= auth_user_expense.filter(created_at__month=curr_month,created_at__year=curr_year).values("amount").aggregate(
                                                                                                    total=Sum("amount")).get("total")
        # to get todays expenses
        todays_total= auth_user_expense.filter(created_at__date=curr_date).values("amount").aggregate(total=Sum("amount")).get("total")

        # to get monthly category wise summary

        monthly_summary= auth_user_expense.filter(created_at__month=curr_month,created_at__year=curr_year).values("category").annotate(total=Sum("amount"))

        # todays summary
        todays_summary=auth_user_expense.filter(created_at__date=curr_date).values("category").annotate(total=Sum("amount"))
        response_data["todays_total"]=todays_total
        response_data["monthly_total"]=monthly_total
        response_data["monthly_summary"]=monthly_summary
        response_data["todays_summary"]=todays_summary

        return Response(response_data)

    

class BillScanView(APIView):

    authentication_classes=[authentication.TokenAuthentication]

    permission_classes = [permissions.IsAuthenticated]

    parser_classes = [MultiPartParser, FormParser] # used for image parsing

    def post(self, request):

        bill_image = request.FILES.get("bill_image")

        if not bill_image:
            return Response(
                {"error": "Please upload a bill image"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            data = scan_bill(bill_image)

            """
            "data":{"amount":1010.0,"category":"Bills","payment_method":null,"title":"Electricity Bill"}
            """
            serializer_instance=ExpenseSerializer(data=data)
            if serializer_instance.is_valid():
                serializer_instance.save(owner=request.user)

                return Response({
                    "message": "Bill scanned successfully",
                    "data": serializer_instance.data
                })
            else:
                return Response(serializer_instance.errors)

        except Exception as e:

            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


