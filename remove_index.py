from app.database import contracts_collection, analysis_collection

# Remove old unique indexes
contracts_collection.drop_index("contract_id_1")
analysis_collection.drop_index("analysis_id_1")

print("Old indexes removed successfully!")