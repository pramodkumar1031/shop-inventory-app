data "terraform_remote_state" "foundation" {
  backend = "s3"

  config = {
    bucket = "shop-inventory-tfstate-310792824232"

    key = "shop-inventory/foundation/terraform.tfstate"

    region = var.aws_region
  }
}

locals {
  f = data.terraform_remote_state.foundation.outputs

  image_uri = "${local.f.ecr_repository_url}:${var.image_tag}"
}

# ECS Task Definition
resource "aws_ecs_task_definition" "app" {
  family = "shop-inventory-task"

  requires_compatibilities = ["FARGATE"]

  network_mode = "awsvpc"

  cpu    = "512"
  memory = "1024"

  execution_role_arn = local.f.execution_role_arn

  container_definitions = jsonencode([
    {
      name      = "shop-inventory-container"
      image     = local.image_uri
      essential = true

      portMappings = [
        {
          containerPort = 5000
          hostPort      = 5000
          protocol      = "tcp"
        }
      ]

      environment = [
        {
          name  = "DB_HOST"
          value = local.f.rds_endpoint
        },
        {
          name  = "DB_PORT"
          value = "3306"
        },
        {
          name  = "DB_NAME"
          value = "shop_inventory"
        },
        {
          name  = "DB_USER"
          value = "shop_user"
        },
        {
          name  = "PORT"
          value = "5000"
        }
      ]

      secrets = [
        {
          name      = "DB_PASSWORD"
          valueFrom = local.f.app_db_secret_arn
        }
      ]

      logConfiguration = {
        logDriver = "awslogs"

        options = {
          "awslogs-group"         = "/ecs/shop-inventory"
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "ecs"
        }
      }
    }
  ])
}

# ECS Service
resource "aws_ecs_service" "app" {
  name = "shop-inventory-service"

  cluster = local.f.ecs_cluster_name

  task_definition = aws_ecs_task_definition.app.arn

  desired_count = var.desired_count

  launch_type      = "FARGATE"
  platform_version = "LATEST"

  health_check_grace_period_seconds = 60

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  network_configuration {
    subnets = local.f.public_subnet_ids

    security_groups = [
      local.f.ecs_security_group_id
    ]

    assign_public_ip = true
  }

  load_balancer {
    target_group_arn = local.f.target_group_arn

    container_name = "shop-inventory-container"

    container_port = 5000
  }
}