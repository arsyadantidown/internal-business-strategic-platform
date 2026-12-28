from app.api.activities.repository import ActivityRepository

class ActivityUseCase:
    def __init__(self, repository: ActivityRepository):
        self.repository = repository

    async def list_activities(
        self,
        page: int = 1,
        page_size: int = 10,
        action: str | None = None,
        entity_type: str | None = None,
    ):
        result = await self.repository.get_all(
            page=page,
            page_size=page_size,
            action=action,
            entity_type=entity_type,
        )

        return {
            "items": [
                {
                    "id": str(item.id),
                    "action": item.action,
                    "actor": {
                        "id": str(item.actor_id),
                        "name": item.actor_name,
                        "role_id": (
                            str(item.actor_role_id)
                            if item.actor_role_id
                            else None
                        ),
                        "role_name": item.actor_role_name,
                    },
                    "entity_type": item.entity_type,
                    "entity": {
                        "id": (
                            str(item.entity_id)
                            if item.entity_id
                            else None
                        ),
                        "name": item.entity_name,
                    },
                    "details": item.details,
                    "date": (
                        item.created_at.isoformat()
                        if item.created_at
                        else None
                    ),
                }
                for item in result["items"]
            ],
            "pagination": result["pagination"],
        }
