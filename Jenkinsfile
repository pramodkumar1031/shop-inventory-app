
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        AWS_REGION = 'us-east-1'
        AWS_ACCOUNT_ID = '310792824232'
        ECR_REPOSITORY = 'ecscluster_deployemnt'
        TF_IN_AUTOMATION = 'true'
        TF_INPUT = 'false'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm

                sh 'git rev-parse --short HEAD'
            }
        }

        stage('Validate Tools and Code') {
            steps {
                sh '''
                    set -e

                    python3 --version
                    docker --version
                    aws --version
                    terraform version

                    python3 -m py_compile app.py

                    test -f Dockerfile
                    test -f Jenkinsfile

                    terraform -chdir=terraform/foundation fmt -check
                    terraform -chdir=terraform/application fmt -check

                    aws sts get-caller-identity
                '''
            }
        }

        stage('Terraform - Create Infrastructure') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'jenkins-public-cidr',
                        variable: 'JENKINS_PUBLIC_CIDR'
                    )
                ]) {
                    dir('terraform/foundation') {
                        sh '''
                            set -e

                            terraform init

                            terraform validate

                            terraform plan \
                              -var="jenkins_public_cidr=${JENKINS_PUBLIC_CIDR}" \
                              -out=tfplan

                            terraform apply -auto-approve tfplan

                            terraform output
                        '''
                    }
                }
            }
        }

        stage('Docker Build and Push to ECR') {
            steps {
                script {
                    env.IMAGE_TAG = "build-${env.BUILD_NUMBER}"

                    env.ECR_URI = sh(
                        script: '''
                            cd terraform/foundation
                            terraform output -raw ecr_repository_url
                        ''',
                        returnStdout: true
                    ).trim()
                }

                sh '''
                    set -e

                    aws ecr get-login-password \
                      --region "$AWS_REGION" |
                      docker login \
                      --username AWS \
                      --password-stdin \
                      "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"

                    docker build \
                      --pull \
                      -t "$ECR_URI:$IMAGE_TAG" .

                    docker push "$ECR_URI:$IMAGE_TAG"
                '''
            }
        }

        stage('Initialize MySQL Database') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'shop-db-password',
                        variable: 'APP_DB_PASSWORD'
                    )
                ]) {
                    sh '''
                        set +x
                        set -e

                        export RDS_MASTER_SECRET_ARN=$(
                          cd terraform/foundation &&
                          terraform output -raw rds_master_secret_arn
                        )

                        export DB_HOST=$(
                          cd terraform/foundation &&
                          terraform output -raw rds_endpoint
                        )

                        python3 -m venv .venv

                        .venv/bin/pip install \
                          boto3 mysql-connector-python

                        .venv/bin/python scripts/bootstrap_db.py

                        APP_DB_SECRET_ARN=$(
                          cd terraform/foundation &&
                          terraform output -raw app_db_secret_arn
                        )

                        aws secretsmanager put-secret-value \
                          --region "$AWS_REGION" \
                          --secret-id "$APP_DB_SECRET_ARN" \
                          --secret-string "$APP_DB_PASSWORD" \
                          >/dev/null

                        echo "Database initialization completed."
                    '''
                }
            }
        }

        stage('Terraform - ECS Application Deployment') {
            steps {
                dir('terraform/application') {
                    sh '''
                        set -e

                        terraform init

                        terraform validate

                        terraform plan \
                          -var="image_tag=${IMAGE_TAG}" \
                          -out=tfplan

                        terraform apply -auto-approve tfplan
                    '''
                }
            }
        }

        stage('Verify ECS Deployment') {
            steps {
                script {
                    env.ECS_CLUSTER = sh(
                        script: '''
                            cd terraform/application
                            terraform output -raw cluster_name
                        ''',
                        returnStdout: true
                    ).trim()

                    env.ECS_SERVICE = sh(
                        script: '''
                            cd terraform/application
                            terraform output -raw service_name
                        ''',
                        returnStdout: true
                    ).trim()

                    env.APP_URL = sh(
                        script: '''
                            cd terraform/application
                            terraform output -raw application_url
                        ''',
                        returnStdout: true
                    ).trim()
                }

                sh '''
                    set -e

                    aws ecs wait services-stable \
                      --cluster "$ECS_CLUSTER" \
                      --services "$ECS_SERVICE" \
                      --region "$AWS_REGION"

                    echo "Application URL: $APP_URL"

                    curl --fail \
                      --retry 12 \
                      --retry-delay 10 \
                      "$APP_URL/health"
                '''
            }
        }
    }

    post {
        success {
            echo 'Shop Inventory deployment successful!'
            echo 'Check the verification stage for the ALB URL.'
        }

        failure {
            echo 'Deployment failed. Check the first failed stage.'
        }

        always {
            sh '''
                rm -f terraform/foundation/tfplan
                rm -f terraform/application/tfplan
            '''
        }
    }
}
