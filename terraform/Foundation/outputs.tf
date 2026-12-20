output "ecr_repository_url" {
  value = aws_ecr_repository.app.repository_url
}

output "rds_endpoint" {
  value = aws_db_instance.mysql.address
}

output "rds_master_secret_arn" {
  value = aws_db_instance.mysql.master_user_secret[0].secret_arn
}

output "app_db_secret_arn" {
  value = aws_secretsmanager_secret.app_password.arn
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.app.name
}

output "ecs_security_group_id" {
  value = aws_security_group.ecs.id
}

output "public_subnet_ids" {
  value = aws_subnet.public[*].id
}

output "target_group_arn" {
  value = aws_lb_target_group.app.arn
}

output "execution_role_arn" {
  value = aws_iam_role.execution.arn
}

output "alb_dns_name" {
  value = aws_lb.app.dns_name
}