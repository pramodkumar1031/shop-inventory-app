output "application_url" {
  value = "http://${data.terraform_remote_state.foundation.outputs.alb_dns_name}"
}

output "cluster_name" {
  value = data.terraform_remote_state.foundation.outputs.ecs_cluster_name
}

output "service_name" {
  value = aws_ecs_service.app.name
}