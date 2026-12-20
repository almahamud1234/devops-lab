output "generated_file_path" {
  description = "Path to the Terraform-managed local file"
  value       = local_file.lab_summary.filename
}
