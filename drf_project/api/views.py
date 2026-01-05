import random
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings
from twilio.rest import Client
from .models import OTP
from .serializers import SendOTPSerializer, VerifyOTPSerializer

client = Client(
    settings.TWILIO_ACCOUNT_SID,
    settings.TWILIO_AUTH_TOKEN
)

def generate_otp():
    return str(random.randint(100000, 999999))


@api_view(['POST'])
def send_otp(request):
    serializer = SendOTPSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    phone = serializer.validated_data['phone']
    code = generate_otp()

    # delete old OTP
    OTP.objects.filter(phone=phone, is_verified=False).delete()

    OTP.objects.create(phone=phone, code=code)

    try:
        client.messages.create(
            body=f"Your OTP is {code}. Valid for {settings.OTP_EXPIRY_MINUTES} minutes.",
            from_=settings.TWILIO_PHONE,  # MUST be Twilio number
            to=phone                     # MUST be verified (trial)
        )
        return Response({"message": "OTP sent successfully"})
    except Exception as e:
        return Response({
            "error": "SMS failed",
            "details": str(e)
        }, status=400)


@api_view(['POST'])
def verify_otp(request):
    serializer = VerifyOTPSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    phone = serializer.validated_data['phone']
    code = serializer.validated_data['otp']

    otp = OTP.objects.filter(
        phone=phone,
        code=code,
        is_verified=False
    ).last()

    if not otp:
        return Response({"error": "Invalid OTP"}, status=400)

    if otp.is_expired():
        return Response({"error": "OTP expired"}, status=400)

    otp.is_verified = True
    otp.save()

    return Response({"message": "OTP verified successfully"})

#option 2

# import random
# import re
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from django.conf import settings
# from twilio.rest import Client
# from .models import OTP
# from .serializers import SendOTPSerializer, VerifyOTPSerializer
#
# client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
#
# def generate_otp():
#     return str(random.randint(100000, 999999))
#
# def is_valid_phone(phone):
#     # E.164 format: + followed by 10-15 digits, no spaces/dashes
#     return re.match(r'^\+\d{10,15}$', phone)
#
# @api_view(['POST'])
# def send_otp(request):
#     serializer = SendOTPSerializer(data=request.data)
#     if not serializer.is_valid():
#         return Response(serializer.errors, status=400)
#
#     phone = serializer.validated_data['phone'].strip().replace(" ", "")  # remove spaces
#     if not is_valid_phone(phone):
#         return Response({"error": "Invalid phone format. Must be +CountryCodeNumber"}, status=400)
#
#     code = generate_otp()
#     # Delete old unverified OTP
#     OTP.objects.filter(phone=phone, is_verified=False).delete()
#     OTP.objects.create(phone=phone, code=code)
#
#     print("DEBUG: Sending OTP")
#     print("FROM:", settings.TWILIO_PHONE)
#     print("TO:", phone)
#     print("OTP:", code)
#
#     try:
#         client.messages.create(
#             body=f"Your OTP is {code}. Valid for {settings.OTP_EXPIRY_MINUTES} minutes.",
#             from_=settings.TWILIO_PHONE,  # MUST be Twilio number
#             to=phone                      # Verified number (Trial)
#         )
#         return Response({"message": "OTP sent successfully"})
#     except Exception as e:
#         return Response({
#             "error": "SMS failed",
#             "details": str(e)
#         }, status=400)
#
# @api_view(['POST'])
# def verify_otp(request):
#     serializer = VerifyOTPSerializer(data=request.data)
#     if not serializer.is_valid():
#         return Response(serializer.errors, status=400)
#
#     phone = serializer.validated_data['phone'].strip().replace(" ", "")
#     code = serializer.validated_data['otp'].strip()
#
#     otp = OTP.objects.filter(phone=phone, code=code, is_verified=False).last()
#     if not otp:
#         return Response({"error": "Invalid OTP"}, status=400)
#
#     if otp.is_expired():
#         return Response({"error": "OTP expired"}, status=400)
#
#     otp.is_verified = True
#     otp.save()
#     return Response({"message": "OTP verified successfully"})

