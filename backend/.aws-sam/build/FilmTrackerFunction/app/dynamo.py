"""
DynamoDB table access helpers.
"""
import boto3
from typing import Dict, List, Optional, Any
from botocore.exceptions import ClientError
from app.config import TABLE_NAME

# Initialize DynamoDB client
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(TABLE_NAME)


def get_item(pk: str, sk: str) -> Optional[Dict[str, Any]]:
    """Get a single item by PK and SK."""
    try:
        response = table.get_item(Key={'PK': pk, 'SK': sk})
        return response.get('Item')
    except ClientError as e:
        print(f"Error getting item: {e}")
        return None


def put_item(item: Dict[str, Any], condition_expression: Optional[str] = None) -> bool:
    """Put an item into the table with optional condition."""
    try:
        kwargs = {'Item': item}
        if condition_expression:
            kwargs['ConditionExpression'] = condition_expression
        table.put_item(**kwargs)
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return False
        print(f"Error putting item: {e}")
        raise


def update_item(pk: str, sk: str, update_expression: str, 
                expression_values: Dict[str, Any],
                condition_expression: Optional[str] = None) -> bool:
    """Update an item with optional condition."""
    try:
        kwargs = {
            'Key': {'PK': pk, 'SK': sk},
            'UpdateExpression': update_expression,
            'ExpressionAttributeValues': expression_values,
            'ReturnValues': 'ALL_NEW'
        }
        if condition_expression:
            kwargs['ConditionExpression'] = condition_expression
        table.update_item(**kwargs)
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return False
        print(f"Error updating item: {e}")
        raise


def delete_item(pk: str, sk: str, condition_expression: Optional[str] = None) -> bool:
    """Delete an item with optional condition."""
    try:
        kwargs = {'Key': {'PK': pk, 'SK': sk}}
        if condition_expression:
            kwargs['ConditionExpression'] = condition_expression
        table.delete_item(**kwargs)
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
            return False
        print(f"Error deleting item: {e}")
        raise


def query_items(pk: str, sk_condition: Optional[str] = None,
                filter_expression: Optional[str] = None,
                expression_values: Optional[Dict[str, Any]] = None,
                limit: Optional[int] = None,
                exclusive_start_key: Optional[Dict[str, Any]] = None,
                scan_index_forward: bool = True) -> Dict[str, Any]:
    """
    Query items by PK with optional SK condition.
    Returns dict with 'Items' and optional 'LastEvaluatedKey'.
    """
    try:
        kwargs = {
            'KeyConditionExpression': 'PK = :pk',
            'ExpressionAttributeValues': {':pk': pk}
        }
        
        if sk_condition:
            kwargs['KeyConditionExpression'] += f' AND {sk_condition}'
        
        if expression_values:
            kwargs['ExpressionAttributeValues'].update(expression_values)
        
        if filter_expression:
            kwargs['FilterExpression'] = filter_expression
        
        if limit:
            kwargs['Limit'] = limit
        
        if exclusive_start_key:
            kwargs['ExclusiveStartKey'] = exclusive_start_key
        
        kwargs['ScanIndexForward'] = scan_index_forward
        
        response = table.query(**kwargs)
        return {
            'Items': response.get('Items', []),
            'LastEvaluatedKey': response.get('LastEvaluatedKey')
        }
    except ClientError as e:
        print(f"Error querying items: {e}")
        raise


def query_gsi(index_name: str, pk_name: str, pk_value: str,
              sk_condition: Optional[str] = None,
              expression_values: Optional[Dict[str, Any]] = None,
              limit: Optional[int] = None,
              exclusive_start_key: Optional[Dict[str, Any]] = None,
              scan_index_forward: bool = True) -> Dict[str, Any]:
    """
    Query a GSI.
    Returns dict with 'Items' and optional 'LastEvaluatedKey'.
    """
    try:
        kwargs = {
            'IndexName': index_name,
            'KeyConditionExpression': f'{pk_name} = :pk',
            'ExpressionAttributeValues': {':pk': pk_value}
        }
        
        if sk_condition:
            kwargs['KeyConditionExpression'] += f' AND {sk_condition}'
        
        if expression_values:
            kwargs['ExpressionAttributeValues'].update(expression_values)
        
        if limit:
            kwargs['Limit'] = limit
        
        if exclusive_start_key:
            kwargs['ExclusiveStartKey'] = exclusive_start_key
        
        kwargs['ScanIndexForward'] = scan_index_forward
        
        response = table.query(**kwargs)
        return {
            'Items': response.get('Items', []),
            'LastEvaluatedKey': response.get('LastEvaluatedKey')
        }
    except ClientError as e:
        print(f"Error querying GSI: {e}")
        raise


def batch_get_items(keys: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Batch get items by list of {PK, SK} keys."""
    if not keys:
        return []
    
    try:
        response = dynamodb.batch_get_item(
            RequestItems={
                TABLE_NAME: {
                    'Keys': keys
                }
            }
        )
        return response.get('Responses', {}).get(TABLE_NAME, [])
    except ClientError as e:
        print(f"Error batch getting items: {e}")
        raise


def check_item_exists(pk: str, sk: str) -> bool:
    """Check if an item exists."""
    item = get_item(pk, sk)
    return item is not None


def count_items_in_gsi(index_name: str, pk_name: str, pk_value: str) -> int:
    """Count items in a GSI (for checking references)."""
    try:
        response = table.query(
            IndexName=index_name,
            KeyConditionExpression=f'{pk_name} = :pk',
            ExpressionAttributeValues={':pk': pk_value},
            Select='COUNT'
        )
        return response.get('Count', 0)
    except ClientError as e:
        print(f"Error counting items in GSI: {e}")
        raise
