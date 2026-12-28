from datetime import date, datetime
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

class ResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

RegisterStatus = Literal[
    "Need Renewal",
    "Complete",
    "Partner With Distributor",
    "On Progress",
    "Ended",
]

ContractType = Literal["NEW", "RENEWAL"]

ExclusivityStatus = Literal[
    "EXCLUSIVE",
    "NON_EXCLUSIVE",
    "PROJECT_BASED_EXCLUSIVITY",
]

ContactType = Literal["PRIMARY", "SECONDARY"]

DocumentType = Literal["NDA", "PKS"]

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

    @model_validator(mode="after")
    def validate_period(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date harus setelah start_date")

        return self

class PartnershipDocumentInput(StrictModel):
    document_type: DocumentType
    file_url: _optional(1000) = None
    notes: _optional() = None


class PartnershipResourcesInput(StrictModel):
    folder_link: _optional(1000) = None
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
    resources: PartnershipResourcesInput = Field(
        default_factory=PartnershipResourcesInput
    )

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
    is_active: bool | None = None

    company_brand: _required(200) = None
    company_legal_name: _required(255) = None

    city: _optional(150) = None
    country: _optional(150) = None
    website: _optional(500) = None
    resources: PartnershipResourcesInput | None = None

    register_status: RegisterStatus | None = None

    business_description: _optional() = None
    core_solution_category: _optional(150) = None
    partner_label: _optional(150) = None
    product: _optional() = None

    primary_contact: PartnershipContactInput | None = None
    secondary_contact: PartnershipContactInput | None = None

    contract_periods: list[PartnershipContractPeriodInput] | None = Field(
        default=None,
        max_length=50,
    )
    initiatives: list[PartnershipInitiativeInput] | None = Field(
        default=None,
        max_length=100,
    )
    documents: list[PartnershipDocumentInput] | None = Field(
        default=None,
        max_length=100,
    )

class PartnerCategoryResponse(ResponseModel):
    id: UUID
    code: str
    name: str
    description: str | None = None

class PartnerTypeResponse(ResponseModel):
    id: UUID
    code: str
    name: str
    description: str | None = None

class PartnerIdentityResponse(ResponseModel):
    partner_category: PartnerCategoryResponse
    partner_type: PartnerTypeResponse

    company_brand: str
    company_legal_name: str
    business_description: str | None = None
    core_solution_category: str | None = None
    city: str | None = None
    country: str | None = None
    website: str | None = None
    partner_label: str | None = None
    product: str | None = None

class PartnershipStatusResponse(ResponseModel):
    register_status: RegisterStatus


class ContractPeriodResponse(ResponseModel):
    id: UUID
    start_date: date
    end_date: date
    contract_type: ContractType
    exclusivity_status: ExclusivityStatus

class PartnershipDocumentResponse(ResponseModel):
    id: UUID
    document_type: DocumentType
    file_name: str | None = None
    file_url: str | None = None
    mime_type: str | None = None
    file_size: int | None = None
    notes: str | None = None
    uploaded_at: datetime

class PartnershipCreateResponse(ResponseModel):
    id: UUID
    partner_id: UUID
    documents: list[PartnershipDocumentResponse]

class PartnershipContractResponse(ResponseModel):
    periods: list[ContractPeriodResponse]
    documents: list[PartnershipDocumentResponse]

class PartnershipContactResponse(ResponseModel):
    id: UUID
    name: str
    honorific: str | None = None
    position: str | None = None
    phone_number: str | None = None
    email: str | None = None

class PartnershipContactsResponse(ResponseModel):
    primary: PartnershipContactResponse | None = None
    secondary: PartnershipContactResponse | None = None


class InitiativeProjectResponse(ResponseModel):
    id: UUID
    project_code: str
    project_name: str

class InitiativeProductResponse(ResponseModel):
    id: UUID
    product_name: str
    product_description: str | None = None


class InitiativeEndUserResponse(ResponseModel):
    id: UUID
    customer_name: str

class PartnershipInitiativeResponse(ResponseModel):
    id: UUID
    project: InitiativeProjectResponse | None = None
    product: InitiativeProductResponse | None = None
    end_user: InitiativeEndUserResponse | None = None
    contract_lead: ContractLead

class PartnershipResourcesResponse(ResponseModel):
    folder_link: str | None = None
    notes: str | None = None

class PartnershipCompletionStatusResponse(ResponseModel):
    status: Literal["COMPLETE", "INCOMPLETE"]
    completed_fields: int
    total_required_fields: int
    missing_fields: list[str]

class PartnershipDetailResponse(ResponseModel):
    id: UUID
    partner_identity: PartnerIdentityResponse
    partnership_status: PartnershipStatusResponse
    completion_status: PartnershipCompletionStatusResponse
    contract: PartnershipContractResponse
    contacts: PartnershipContactsResponse
    initiatives: list[PartnershipInitiativeResponse]
    resources: PartnershipResourcesResponse

class PartnershipKPIResponse(ResponseModel):
    total_partnerships: int
    active_partnerships: int
    inactive_partnerships: int
    completed_partnerships: int
    incomplete_partnerships: int