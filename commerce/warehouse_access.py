WAREHOUSE_GROUP = "Warehouse fulfillment"


def is_warehouse_worker(user):
    return (
        user.is_active
        and not user.is_superuser
        and user.groups.filter(name=WAREHOUSE_GROUP).exists()
    )
