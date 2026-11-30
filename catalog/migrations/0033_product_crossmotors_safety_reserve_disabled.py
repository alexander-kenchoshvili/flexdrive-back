from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("catalog", "0032_product_supplier_price_review_pending_and_more")]

    operations = [migrations.SeparateDatabaseAndState(
        # Add in place, like the existing product flags; SQLite table rebuilds
        # cannot recreate the production-only PostgreSQL trigram indexes.
        database_operations=[migrations.RunSQL(
            "ALTER TABLE catalog_product ADD COLUMN crossmotors_safety_reserve_disabled boolean NOT NULL DEFAULT FALSE",
            "ALTER TABLE catalog_product DROP COLUMN crossmotors_safety_reserve_disabled",
        )],
        state_operations=[migrations.AddField(
            model_name="product",
            name="crossmotors_safety_reserve_disabled",
            field=models.BooleanField(
                default=False, db_default=False,
                verbose_name="Cross Motors-ის −5 შეზღუდვის გამორთვა",
                help_text=(
                    "მოქმედებს მხოლოდ ამ Cross Motors-ის პროდუქტზე. მონიშვნისას მომწოდებლის "
                    "ხელმისაწვდომ ნაშთს 5 აღარ აკლდება; შეკვეთების ჯავშნები ძალაში რჩება. "
                    "მოქმედებს ყველა მყიდველისთვის. ავტომატურად არ გამოირთვება — შეკვეთის "
                    "დადასტურების შემდეგ მოხსენით მონიშვნა და შეინახეთ."
                ),
            ),
        )],
    )]
