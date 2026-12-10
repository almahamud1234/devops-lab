output "generated_service_files" {
  description = "Map of created service config file paths"
  value = {
    for k, f in local_file.service_manifest : k => f.filename
  }
}
