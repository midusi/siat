import os

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import (
    # VehicleType,
    # InferenceStatus,
    TaskStatus,
    Province,
    District,
    Locality,
)
from app.db import engine

from app.models import User
from passlib.context import CryptContext


pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_static_data():
    with Session(engine) as session:
        # # VEHICLE TYPE
        # if not session.exec(select(VehicleType)).first():
        #     session.add_all([
        #         VehicleType(name="Auto"),
        #         VehicleType(name="Moto"),
        #         VehicleType(name="Camión"),
        #     ])
        #     print("✔ VehicleType cargado.")
        # else:
        #     print("🔁 VehicleType ya tiene datos.")

        # # INFERENCE STATUS
        # if not session.exec(select(InferenceStatus)).first():
        #     session.add_all([
        #         InferenceStatus(name="Procesando"),
        #         InferenceStatus(name="Pausado"),
        #         InferenceStatus(name="Finalizado"),
        #     ])
        #     print("✔ InferenceStatus cargado.")
        # else:
        #     print("🔁 InferenceStatus ya tiene datos.")

        # TASK STATUS
        if session.scalars(select(TaskStatus)).first() is None:
            session.add_all([
                TaskStatus(id="VIDEO_UPLOADED", name="Video subido"),
                TaskStatus(id="CONFIGURED", name="Configurada"),
                TaskStatus(id="READY_TO_PROCESS", name="Lista para procesar"),
                TaskStatus(id="PROCESSING", name="Procesando"),
                TaskStatus(id="PROCESSED", name="Procesado"),
                TaskStatus(id="APPROVED", name="Aprobada"),
                TaskStatus(id="ARCHIVED", name="Archivada"),
            ])
            print("✔ TaskStatus cargado.")
        else:
            # Ensure ARCHIVED exists even if statuses were already seeded
            archived = session.scalars(
                select(TaskStatus).where(TaskStatus.id == "ARCHIVED")
            ).first()
            if not archived:
                session.add(TaskStatus(id="ARCHIVED", name="Archivada"))
                print("✔ TaskStatus ARCHIVED agregado.")
            else:
                print("🔁 TaskStatus ya tiene datos.")

        session.commit()


def seed_admin_user():
    password = os.getenv("ADMIN_PASSWORD")
    if not password:
        print("ADMIN_PASSWORD no está definida; no se crea el usuario admin")
        return

    from app.db import SessionLocal
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                password=pwd.hash(password),
                email="admin@example.com",
                first_name="Admin",
                last_name="User",
                role="ROLE_ADMIN",
                active=True,
            )
            db.add(admin)
            db.commit()
            print("✔ Usuario admin creado (username=admin)")
        else:
            print("🔁 Usuario admin ya existe")
    finally:
        db.close()


def seed_provinces_districts_localities(csv_path="app/indec_datos.csv"):
    df = pd.read_csv(csv_path, sep=";")
    total_inserted = 0

    with Session(engine) as session:
        if session.scalars(select(Province)).first() is None:
            for _, row in df.iterrows():
                locality_name = row["locality_name"].strip()
                district_name = row["district_name"].strip()
                province_name = row["province_name"].strip()

                # Insertar provincia si no existe
                province = session.scalars(
                    select(Province).where(Province.name == province_name)
                ).first()
                if not province:
                    province = Province(name=province_name)
                    session.add(province)
                    session.commit()
                    session.refresh(province)

                # Insertar distrito si no existe
                district = session.scalars(
                    select(District).where(
                        (District.name == district_name) &
                        (District.province_id == province.id)
                    )
                ).first()
                if not district:
                    district = District(name=district_name, province_id=province.id)
                    session.add(district)
                    session.commit()
                    session.refresh(district)

                # Insertar localidad si no existe
                locality = session.scalars(
                    select(Locality).where(
                        (Locality.name == locality_name) &
                        (Locality.district_id == district.id)
                    )
                ).first()
                if not locality:
                    session.add(Locality(name=locality_name, district_id=district.id))
                    total_inserted += 1

            session.commit()
            print(f"✔ Se insertaron {total_inserted} localidades (y sus distritos/provincias si faltaban).")


if __name__ == "__main__":
    seed_static_data()
    seed_admin_user()
    seed_provinces_districts_localities()
    print("✔ Datos cargados.")