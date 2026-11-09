import logging
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.campaign_images import CampaignImage
from app.services.campaign_service import get_campaign_service
from app.services.user_service import get_user_service
from app.utils.text import strip_text

class CampaignImageService:
    def __init__(
        self,
        db: Session,
        campaign_service,
        user_service,
    ):
        self.db = db
        self.campaign_service = campaign_service
        self.user_service = user_service

    def list_for_campaign(self, campaign_id: int):
        try:
            self.campaign_service.get_campaign_entity(campaign_id)
            rows = (
                self.db.query(CampaignImage)
                .filter(CampaignImage.campaign_id == campaign_id)
                .order_by(CampaignImage.sort_order.asc(), CampaignImage.id.asc())
                .all()
            )
            return {"images": [self._serialize_image(i) for i in rows]}
        except HTTPException:
            raise
        except Exception:
            logging.exception("List campaign images failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def create(self, token: str, campaign_id: int, data):
        try:
            user = self.user_service.get_user_from_token(token)
            self.campaign_service.ensure_owner(campaign_id, user.id)

            image_url = strip_text(data.image_url)
            if not image_url:
                raise HTTPException(status_code=422, detail="Image URL is required")

            if data.is_cover:
                self._clear_cover(campaign_id)

            image = CampaignImage(
                campaign_id=campaign_id,
                image_url=image_url,
                is_cover=data.is_cover,
                sort_order=data.sort_order,
            )
            self.db.add(image)
            self.db.commit()
            self.db.refresh(image)
            return {
                "message": "Campaign image created successfully",
                "image": self._serialize_image(image),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Create campaign image failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def update(self, token: str, campaign_id: int, image_id: int, data):
        try:
            user = self.user_service.get_user_from_token(token)
            self.campaign_service.ensure_owner(campaign_id, user.id)
            image = self._get_image(campaign_id, image_id)

            if data.image_url is not None:
                image_url = strip_text(data.image_url)
                if not image_url:
                    raise HTTPException(status_code=422, detail="Image URL is required")
                image.image_url = image_url

            if data.is_cover is not None:
                if data.is_cover:
                    self._clear_cover(campaign_id, exclude_id=image.id)
                image.is_cover = data.is_cover

            if data.sort_order is not None:
                image.sort_order = data.sort_order

            self.db.commit()
            self.db.refresh(image)
            return {
                "message": "Campaign image updated successfully",
                "image": self._serialize_image(image),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Update campaign image failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def delete(self, token: str, campaign_id: int, image_id: int):
        try:
            user = self.user_service.get_user_from_token(token)
            self.campaign_service.ensure_owner(campaign_id, user.id)
            image = self._get_image(campaign_id, image_id)
            self.db.delete(image)
            self.db.commit()
            return {"message": "Campaign image deleted successfully"}
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Delete campaign image failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def _get_image(self, campaign_id: int, image_id: int) -> CampaignImage:
        image = (
            self.db.query(CampaignImage)
            .filter(CampaignImage.id == image_id, CampaignImage.campaign_id == campaign_id)
            .first()
        )
        if not image:
            raise HTTPException(status_code=404, detail="Campaign image not found")
        return image

    def _clear_cover(self, campaign_id: int, exclude_id: int | None = None):
        query = self.db.query(CampaignImage).filter(
            CampaignImage.campaign_id == campaign_id,
            CampaignImage.is_cover == True,  # noqa: E712
        )
        if exclude_id is not None:
            query = query.filter(CampaignImage.id != exclude_id)
        for row in query.all():
            row.is_cover = False

    @staticmethod
    def _serialize_image(image: CampaignImage):
        return {
            "id": image.id,
            "campaign_id": image.campaign_id,
            "image_url": image.image_url,
            "is_cover": bool(image.is_cover),
            "sort_order": image.sort_order,
        }

def get_campaign_image_service(
    db: Session = Depends(get_db),
    campaign_service=Depends(get_campaign_service),
    user_service=Depends(get_user_service),
):
    return CampaignImageService(db, campaign_service, user_service)
