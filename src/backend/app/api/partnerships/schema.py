from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

def _strip_to_none(value):
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value

def _optional(max_length: int | None = None):
    return Annotated[
        Annotated[str, StringConstraints(max_length=max_length)] | None,
        BeforeValidator(_strip_to_none),
    ]

def _required(max_length: int):
    return Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=max_length,
        ),
    ]

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

RegisterStatus = Literal[
    "Need Renewal",
    "Complete",
    "Partner With Distributor",
    "On Progress",
    "Ended",
]

ContractType = Literal["NEW", "RENEWAL"]

ExclusivityStatus = Literal[
    "NON_EXCLUSIVE",
    "PROJECT_BASED_EXCLUSIVITY",
]

ContactType = Literal["PRIMARY", "SECONDARY"]

AgreementType = Literal["NDA", "PKS"]

AgreementStatus = Literal[
    "NOT_STARTED",
    "ACTIVE",
    "EXPIRED",
    "TERMINATED",
]

ContractLead = Literal["PARTNER", "BANGUNINDO"]

class PartnershipContactInput(StrictModel):
    name: _required(150)
    honorific: _optional(30) = None
    position: _optional(150) = None
    phone_number: _optional(50) = None
    email: _optional(255) = None

class PartnershipContractPeriodInput(StrictModel):
    start_date: date
    end_date: date
    contract_type: ContractType
    exclusivity_status: ExclusivityStatus
    previous_period_id: UUID | None = None

    @model_validator(mode="after")
    def validate_period(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date harus setelah start_date")

        if self.contract_type == "NEW" and self.previous_period_id is not None:
            raise ValueError("Kontrak NEW tidak boleh memiliki previous_period_id")

        if self.contract_type == "RENEWAL" and self.previous_period_id is None:
            raise ValueError("Kontrak RENEWAL wajib memiliki previous_period_id")

        return self

class PartnershipAgreementInput(StrictModel):
    agreement_type: AgreementType
    status: AgreementStatus = "NOT_STARTED"
    start_date: date | None = None
    end_date: date | None = None
    file_url: _optional(1000) = None
    previous_agreement_id: UUID | None = None

    @model_validator(mode="after")
    def validate_agreement(self):
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date <= self.start_date
        ):
            raise ValueError("end_date harus setelah start_date")

        return self

class PartnershipDocumentInput(StrictModel):
    file_name: _required(255)
    file_url: _required(1000)
    mime_type: _optional(150) = None
    file_size: int | None = Field(default=None, ge=0)
    notes: _optional() = None

class PartnershipInitiativeInput(StrictModel):
    project_id: UUID
    product_id: UUID | None = None
    end_user_id: UUID
    contract_lead: ContractLead

class PartnershipCreateRequest(StrictModel):
    partner_type_id: UUID

    company_brand: _required(200)
    company_legal_name: _required(255)
    city: _optional(150) = None
    country: _optional(150) = None
    website: _optional(500) = None
    folder_link: _optional(1000) = None

    register_status: RegisterStatus

    business_description: _optional() = None
    core_solution_category: _optional(150) = None
    partner_label: _optional(150) = None
    product: _optional() = None

    primary_contact: PartnershipContactInput
    secondary_contact: PartnershipContactInput | None = None

    contract_periods: list[PartnershipContractPeriodInput] = Field(
        default_factory=list,
        max_length=50,
    )
    agreements: list[PartnershipAgreementInput] = Field(
        default_factory=list,
        max_length=20,
    )
    documents: list[PartnershipDocumentInput] = Field(
        default_factory=list,
        max_length=100,
    )
    initiatives: list[PartnershipInitiativeInput] = Field(
        default_factory=list,
        max_length=100,
    )

class PartnershipUpdateRequest(StrictModel):
    partner_type_id: UUID | None = None

    company_brand: _required(200) = None
    company_legal_name: _required(255) = None

    city: _optional(150) = None
    country: _optional(150) = None
    website: _optional(500) = None
    folder_link: _optional(1000) = None

    register_status: RegisterStatus | None = None

    business_description: _optional() = None
    core_solution_category: _optional(150) = None
    partner_label: _optional(150) = None
    product: _optional() = None
