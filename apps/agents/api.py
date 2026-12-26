from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers, status
from rest_framework.exceptions import NotFound
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.access.catalogue import FEATURES, Perm
from apps.access.intent import HEADER

from . import runtime
from .models import AgentRun, AgentStep
from .queries import run_with_steps, runs_with_steps
from .registry import ACTIONS, AGENTS, GOALS
from .visibility import visible_error, visible_step


class StepSerializer(serializers.ModelSerializer):
    """Needs the viewer's access in its context and fails without it."""

    withheld = serializers.BooleanField(read_only=True, default=False)

    def to_representation(self, step):
        return super().to_representation(step) | visible_step(step, self.context["access"])

    class Meta:
        model = AgentStep
        fields = [
            "position",
            "action_key",
            "status",
            "preview_id",
            "preview",
            "result",
            "error",
            "withheld",
            "attempts",
            "decided_at",
            "decision_note",
        ]


class RunSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(source="public_id")
    delegated_by = serializers.UUIDField(source="delegated_by.public_id", default=None)
    steps = StepSerializer(many=True)
    waiting_for_queue = serializers.BooleanField()
    error = serializers.SerializerMethodField()

    def get_error(self, run) -> str:
        return visible_error(run, self.context["access"])

    class Meta:
        model = AgentRun
        fields = [
            "id",
            "agent_key",
            "goal_key",
            "goal_input",
            "status",
            "waiting_for_queue",
            "error",
            "delegated_by",
            "created_at",
            "finished_at",
            "steps",
        ]


class DelegateSerializer(serializers.Serializer):
    goal = serializers.CharField()
    input = serializers.DictField(default=dict)


class DecisionSerializer(serializers.Serializer):
    step = serializers.IntegerField(min_value=0)
    preview_id = serializers.UUIDField(help_text="The step's preview_id, as shown to the person.")
    approve = serializers.BooleanField()
    note = serializers.CharField(max_length=500, allow_blank=True, default="")


ACTING_FOR = OpenApiParameter(
    HEADER,
    str,
    OpenApiParameter.HEADER,
    required=True,
    description="The organization ID from /context that this change is for. "
    "Refused with 409 organization_changed when it is no longer the active one.",
)


class ContextView(APIView):
    """Effective access for web, PWA and packaged clients, so locks look the same everywhere."""

    required_permission = Perm.HOME

    @extend_schema(responses={200: dict})
    def get(self, request):
        access = request.access
        return Response(
            {
                "user": {"id": str(access.user.public_id), "name": str(access.user)},
                "organization": {
                    "id": str(access.organization.public_id),
                    "name": access.organization.name,
                },
                "role": access.role,
                "plan": access.plan,
                "preview": access.preview is not None,
                "permissions": sorted(access.permissions),
                "features": {key: access.feature_state(key).value for key in FEATURES},
            }
        )


class CapabilityView(APIView):
    """The agent tool catalogue: what can be done, what it needs and what requires approval."""

    required_permission = Perm.AGENTS_VIEW
    required_feature = runtime.FEATURE

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(
            {
                "agents": [
                    {"key": a.key, "name": str(a.name), "purpose": str(a.purpose), "tools": a.tools}
                    for a in AGENTS.values()
                ],
                "goals": [
                    {"key": g.key, "agent": g.agent, "label": str(g.label)} for g in GOALS.values()
                ],
                "actions": [
                    {
                        "key": a.key,
                        "module": a.module,
                        "label": str(a.label),
                        "risk": a.risk.value,
                        "permission": a.permission,
                        "requires_approval": a.needs_approval,
                    }
                    for a in ACTIONS.values()
                ],
            }
        )


class RunListView(ListAPIView):
    serializer_class = RunSerializer
    required_feature = runtime.FEATURE

    @property
    def required_permission(self):
        return Perm.AGENTS_DELEGATE if self.request.method == "POST" else Perm.AGENTS_VIEW

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return AgentRun.all_tenants.none()
        return AgentRun.objects.all()

    def get_serializer_context(self):
        return {"request": self.request, "access": getattr(self.request, "access", None)}

    def paginate_queryset(self, queryset):
        keys = [run.pk for run in super().paginate_queryset(queryset)]
        loaded = runs_with_steps(keys)
        return [loaded[key] for key in keys if key in loaded]

    @extend_schema(
        request=DelegateSerializer,
        responses={201: RunSerializer, 200: RunSerializer},
        parameters=[
            ACTING_FOR,
            OpenApiParameter("Idempotency-Key", str, OpenApiParameter.HEADER, required=True),
        ],
    )
    def post(self, request):
        body = DelegateSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        run, created = runtime.start(
            request.access,
            body.validated_data["goal"],
            body.validated_data["input"],
            request.headers.get("Idempotency-Key", ""),
        )
        run = run_with_steps(run.public_id)
        code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(RunSerializer(run, context=self.get_serializer_context()).data, status=code)


class RunView(APIView):
    required_permission = Perm.AGENTS_VIEW
    required_feature = runtime.FEATURE

    def respond(self, public_id):
        context = {"access": self.request.access}
        return Response(RunSerializer(self.find(public_id), context=context).data)

    def find(self, public_id):
        run = run_with_steps(public_id)
        if run is None:
            raise NotFound
        return run

    @extend_schema(responses=RunSerializer)
    def get(self, request, public_id):
        return self.respond(public_id)


class RunDecisionView(RunView):
    required_permission = Perm.AGENTS_APPROVE
    http_method_names = ["post"]

    @extend_schema(request=DecisionSerializer, responses=RunSerializer, parameters=[ACTING_FOR])
    def post(self, request, public_id):
        body = DecisionSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        data = body.validated_data
        runtime.decide(
            request.access,
            self.find(public_id),
            data["step"],
            data["preview_id"],
            approve=data["approve"],
            note=data["note"],
        )
        return self.respond(public_id)


class RunCancelView(RunView):
    required_permission = Perm.AGENTS_DELEGATE
    http_method_names = ["post"]

    @extend_schema(request=None, responses=RunSerializer, parameters=[ACTING_FOR])
    def post(self, request, public_id):
        runtime.cancel(request.access, self.find(public_id))
        return self.respond(public_id)


class RunRetryView(RunView):
    required_permission = Perm.AGENTS_DELEGATE
    http_method_names = ["post"]

    @extend_schema(request=None, responses=RunSerializer, parameters=[ACTING_FOR])
    def post(self, request, public_id):
        runtime.retry(request.access, self.find(public_id))
        return self.respond(public_id)
