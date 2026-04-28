from backend.app_20credit.services.research_data_service import ensure_monthly_dataset
from backend.app_20credit.services.research_model_service import ResearchModelService


if __name__ == "__main__":
    frame = ensure_monthly_dataset()
    service = ResearchModelService()
    bundle = service.ensure_bundle()
    print(f"Rows: {frame.shape[0]}")
    print(f"Best model: {bundle['best_model_name']}")
